"""
Async crew runner for hybrid sequential/parallel execution.

Provides helpers to run research-oriented CrewAI tasks concurrently by
delegating blocking task execution to a background executor and to
coordinate a hybrid execution pipeline for the full crew workflow.
"""

# Standard library imports
import asyncio
from typing import Any

# Third-party imports
from crewai import Crew, Process

# Local application imports
from .logging_config import get_logger
from .progress_tracker import ProgressTracker
from .tools.image_generator import (
    extract_prompts_from_markdown,
    generate_images_from_prompts_async,
)
from .utils import (
    cleanup_background_source_files,
    cleanup_deliverable_source_files,
    compile_background_file,
    compile_deliverable_file,
    ensure_background_filename,
    ensure_deliverable_filename,
    get_output_dir,
    persist_background_sources,
    persist_deliverable_sources,
)


logger = get_logger(__name__)


async def _run_task_async(
    task: Any,
    task_name: str,
    product_name: str,
    progress_tracker: ProgressTracker | None = None,
) -> tuple[str, Any]:
    """
    Execute a CrewAI task in a background thread by creating a mini-crew.

    CrewAI tasks must be executed as part of a Crew, so we create a single-task
    crew for each task to enable parallel execution.

    Args:
        task: CrewAI Task instance to execute.
        task_name: Identifier for logging/progress tracking.
        product_name: Product name passed to the task input payload.
        progress_tracker: Optional tracker for UI updates.

    Returns:
        Tuple containing the task name and its execution result.
    """
    loop = asyncio.get_running_loop()

    if progress_tracker:
        progress_tracker.update(task_name=f"Running {task_name}...")

    def execute_task() -> Any:
        """Execute a single task by creating a mini-crew."""
        # Create a mini-crew with just this task and its agent
        mini_crew = Crew(
            agents=[task.agent],
            tasks=[task],
            process=Process.sequential,
            verbose=False,
        )
        # Execute the mini-crew
        result = mini_crew.kickoff(inputs={"product_name": product_name})
        # Extract the task output from the result
        # CrewAI returns a CrewOutput object with tasks_output attribute
        # Each task output has a .raw attribute containing the actual output
        if hasattr(result, "tasks_output") and result.tasks_output:
            task_output = result.tasks_output[0]
            # Access the raw output from the task output object
            if hasattr(task_output, "raw"):
                return task_output.raw
            elif hasattr(task_output, "output"):
                return task_output.output
            else:
                # Fallback: return the task output object as string
                return str(task_output)
        elif isinstance(result, dict):
            # Handle dict-based results (if CrewAI changes format)
            if "tasks_output" in result and result["tasks_output"]:
                task_output = result["tasks_output"][0]
                if isinstance(task_output, dict) and "raw" in task_output:
                    return task_output["raw"]
                return task_output
            return result
        else:
            # Fallback: return the result as-is
            return str(result) if result else ""

    result = await loop.run_in_executor(None, execute_task)
    return task_name, result


async def run_research_agents_parallel(
    product_name: str, progress_tracker: ProgressTracker | None = None
) -> tuple[dict[str, Any], list[str]]:
    """
    Run the three research agents in parallel using an event loop executor.

    Args:
        product_name: Name of the product the crew is working on.
        progress_tracker: Optional tracker for reporting task progress.

    Returns:
        Tuple of (results, errors). results maps task names to their outputs
        for tasks that succeeded; errors contains a message per task that
        raised, so callers can surface partial-failure to the user instead
        of silently receiving a results dict with missing keys.
    """
    from .crew import YoutubeProductCrew

    crew_instance = YoutubeProductCrew(product_name=product_name)

    task_names = ["openai_research", "deepseek_research", "gemini_research"]
    openai_task = crew_instance.openai_research()
    deepseek_task = crew_instance.deepseek_research()
    gemini_task = crew_instance.gemini_research()

    results = await asyncio.gather(
        _run_task_async(openai_task, "openai_research", product_name, progress_tracker),
        _run_task_async(deepseek_task, "deepseek_research", product_name, progress_tracker),
        _run_task_async(gemini_task, "gemini_research", product_name, progress_tracker),
        return_exceptions=True,
    )

    research_results: dict[str, Any] = {}
    research_errors: list[str] = []
    for task_name, item in zip(task_names, results, strict=False):
        if isinstance(item, Exception):
            logger.error(f"Research task '{task_name}' failed: {item}")
            research_errors.append(f"{task_name}: {item}")
            continue

        _, output = item
        research_results[task_name] = output

    return research_results, research_errors


async def run_crew_hybrid(
    product_name: str, progress_tracker: ProgressTracker | None = None
) -> dict[str, Any]:
    """
    Execute the crew workflow using a hybrid parallel/sequential pipeline.

    Phase 1: Run the three research agents in parallel.
    Phase 2: Run the research manager sequentially to synthesize findings.
    Phase 3: Run content generation tasks concurrently.
    Phase 4: Trigger asynchronous image generation based on the prompts.

    Args:
        product_name: Name of the product for the crew run.
        progress_tracker: Optional tracker for reporting progress.

    Returns:
        Dictionary containing the aggregated results for each phase.
    """
    from .crew import YoutubeProductCrew

    crew_instance = YoutubeProductCrew(product_name=product_name)

    if progress_tracker:
        progress_tracker.start("Running research agents in parallel...")

    research_results, research_errors = await run_research_agents_parallel(
        product_name, progress_tracker
    )

    if progress_tracker:
        progress_tracker.update(task_name="Synthesizing research...")

    _, final_report = await _run_task_async(
        crew_instance.final_report(),
        "final_report",
        product_name,
        progress_tracker,
    )

    if progress_tracker:
        progress_tracker.update(task_name="Generating content...")

    content_tasks = [
        _run_task_async(crew_instance.script_writing_task(), "script", product_name, progress_tracker),
        _run_task_async(crew_instance.keywords_task(), "keywords", product_name, progress_tracker),
        _run_task_async(crew_instance.title_task(), "title", product_name, progress_tracker),
        _run_task_async(crew_instance.description_task(), "description", product_name, progress_tracker),
        _run_task_async(
            crew_instance.image_prompt_generation_task(),
            "image_prompts",
            product_name,
            progress_tracker,
        ),
    ]

    raw_content_results = await asyncio.gather(*content_tasks, return_exceptions=True)

    content_results: dict[str, Any] = {}
    content_errors = []
    for item in raw_content_results:
        if isinstance(item, Exception):
            logger.error(f"Content task failed: {item}")
            content_errors.append(str(item))
            continue
        task_name, output = item
        content_results[task_name] = output

    prompt_markdown = content_results.get("image_prompts")
    if prompt_markdown is None:
        logger.warning("Image prompt generation task returned no content")
        prompt_text = ""
    elif isinstance(prompt_markdown, str):
        prompt_text = prompt_markdown
    else:
        prompt_text = str(prompt_markdown)

    prompt_list = extract_prompts_from_markdown(prompt_text)

    images_result: dict[str, Any] = {
        "success": [],
        "failed": [],
        "total_prompts": 0,
        "images_generated": 0,
    }

    if prompt_list:
        if progress_tracker:
            progress_tracker.update(task_name="Generating images...")

        images_result = await generate_images_from_prompts_async(
            product_name=product_name,
            prompts=prompt_list,
            output_dir=get_output_dir("images"),
            max_concurrent=3,
        )
    else:
        logger.warning("No prompts found for async image generation; skipping image phase")

    background_sources = {
        "openai_research": research_results.get("openai_research"),
        "deepseek_research": research_results.get("deepseek_research"),
        "gemini_research": research_results.get("gemini_research"),
        "final_report": final_report,
        "image_prompts": prompt_text,
        "image_generation_report": _format_image_generation_summary(images_result),
    }

    persist_background_sources(background_sources)

    # Persist deliverable sources before compilation
    persist_deliverable_sources(content_results)

    normalized_product_name = product_name.strip()
    background_file: str | None = None
    try:
        compiled_path = compile_background_file(normalized_product_name)
        compiled_path = ensure_background_filename(normalized_product_name, compiled_path)
        background_file = str(compiled_path)
        cleanup_background_source_files()
    except Exception as exc:
        logger.warning(f"Failed to compile background insights file: {exc}")

    deliverable_file: str | None = None
    try:
        deliverable_path = compile_deliverable_file(normalized_product_name)
        deliverable_path = ensure_deliverable_filename(normalized_product_name, deliverable_path)
        deliverable_file = str(deliverable_path)
        cleanup_deliverable_source_files()
    except Exception as exc:
        logger.warning(f"Failed to compile deliverable file: {exc}")

    if progress_tracker:
        progress_tracker.complete("Hybrid crew run complete")

    return {
        "success": True,
        "message": "Crew execution completed",
        "research": research_results,
        "research_errors": research_errors,
        "final_report": final_report,
        "content": content_results,
        "content_errors": content_errors,
        "images": images_result,
        "background_file": background_file,
        "deliverable_file": deliverable_file,
    }


def _format_image_generation_summary(images_result: dict[str, Any]) -> str:
    """
    Format async image generation results into a markdown summary.

    Args:
        images_result: Result dictionary from generate_images_from_prompts_async.

    Returns:
        Markdown string summarizing image generation outcome.
    """
    if not images_result:
        return "No image generation data available."

    lines = [
        "### Image Generation Summary",
        "",
        f"Total prompts processed: {images_result.get('total_prompts', 0)}",
        f"Images generated: {images_result.get('images_generated', 0)}",
        f"Failed generations: {len(images_result.get('failed', []))}",
        "",
    ]

    if images_result.get("success"):
        lines.append("#### Successful Images")
        for item in images_result["success"]:
            lines.append(f"- Image {item.get('index')}: {item.get('filename')}")
            lines.append(f"  Prompt: {item.get('prompt', '')}")
        lines.append("")

    if images_result.get("failed"):
        lines.append("#### Failed Attempts")
        for item in images_result["failed"]:
            lines.append(f"- Image {item.get('index')}: {item.get('error')}")
            lines.append(f"  Prompt: {item.get('prompt', '')}")
        lines.append("")

    lines.append(f"Images saved to: {images_result.get('images_output_dir', get_output_dir('images'))}")

    return "\n".join(lines).strip()

