"""
CrewAI crew definition for YouTube Product Crew.
"""

# Standard library imports
from pathlib import Path
from typing import Any, Dict, Optional

# Third-party imports
import yaml
from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

# Local application imports
from .constants import (
    OUTPUT_FILE_DEEPSEEK_RESEARCH,
    OUTPUT_FILE_DESCRIPTION,
    OUTPUT_FILE_FINAL_REPORT,
    OUTPUT_FILE_GEMINI_RESEARCH,
    OUTPUT_FILE_IMAGE_GENERATION_REPORT,
    OUTPUT_FILE_IMAGE_PROMPTS,
    OUTPUT_FILE_KEYWORDS,
    OUTPUT_FILE_OPENAI_RESEARCH,
    OUTPUT_FILE_SCRIPT,
    OUTPUT_FILE_TITLE,
)
from .logging_config import get_logger
from .tools.dalle_tool import DalleImageGeneratorTool
from .utils import get_output_dir

logger = get_logger(__name__)


@CrewBase
class YoutubeProductCrew:
    """
    YouTube Product Crew for generating YouTube content.
    
    Manages agents and tasks for creating YouTube video content including
    research reports, video scripts, SEO keywords, titles, descriptions, and
    image generation prompts. Uses CrewAI framework to orchestrate multiple
    AI agents working together to produce complete YouTube content packages.
    
    The crew dynamically loads agent and task configurations from YAML files,
    creates and caches agent and task instances, and orchestrates the execution
    of multiple AI agents to generate comprehensive YouTube content for products.
    
    Attributes:
        agents_config: Dictionary of agent configurations loaded from YAML file.
            Keys are agent names (e.g., "researcher", "script_writer"), values are
            dictionaries containing agent configuration including role, goal, backstory,
            and tools. Loaded from config/agents.yaml.
        tasks_config: Dictionary of task configurations loaded from YAML file.
            Keys are task names (e.g., "research_task", "script_task"), values are
            dictionaries containing task configuration including description, expected_output,
            and agent assignment. Loaded from config/tasks.yaml.
        product_name: Optional product name for the current crew execution.
            If provided, this is used to customize task descriptions and provide context
            to agents. Stored when the crew is instantiated and used throughout execution.
        _agent_cache: Dictionary cache of created Agent instances, keyed by agent name.
            Used to avoid recreating the same agent multiple times during crew execution.
            Agents are created lazily when needed and cached for reuse.
        _task_cache: Dictionary cache of created Task instances, keyed by task name.
            Used to avoid recreating the same task multiple times during crew execution.
            Tasks are created lazily when needed and cached for reuse.
    """

    agents_config: Dict[str, Any]
    tasks_config: Dict[str, Any]

    def __init__(self, product_name: Optional[str] = None) -> None:
        """
        Initialize the YouTube Product Crew.
        
        Loads agent and task configurations from YAML files and initializes
        caches for agents and tasks. The product name is stored for use in
        task descriptions and context.
        
        Args:
            product_name: Optional product name for the current crew execution.
                If provided, this will be used to customize task descriptions
                and provide context to agents.
        """
        super().__init__()
        # Load configs manually to avoid CrewAI's automatic mapping which can cause
        # issues with dynamic agent/task creation from YAML files
        self.agents_config = self._load_config("config/agents.yaml")
        self.tasks_config = self._load_config("config/tasks.yaml")

        # Cache agents and tasks to avoid recreating them on each access, improving
        # performance and ensuring consistent instances throughout crew execution
        self._agent_cache: Dict[str, Agent] = {}
        self._task_cache: Dict[str, Task] = {}

        # Store product name to customize task descriptions and provide context
        # to agents during crew execution
        self.product_name: Optional[str] = product_name

    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """
        Load YAML configuration file.
        
        Args:
            config_path: Relative path to the YAML configuration file from this module.
            
        Returns:
            Dictionary containing the parsed YAML configuration.
            
        Raises:
            FileNotFoundError: When the configuration file doesn't exist.
            yaml.YAMLError: When the YAML file is malformed.
            PermissionError: When the file cannot be read due to permissions.
            OSError: When there's an operating system error accessing the file.
        """
        full_path = Path(__file__).parent / config_path
        
        try:
            with open(full_path, "r", encoding="utf-8") as file:
                try:
                    config_data = yaml.safe_load(file)
                    if config_data is None:
                        logger.warning(f"Configuration file '{config_path}' is empty or contains no data")
                        return {}
                    return config_data
                except yaml.YAMLError as e:
                    logger.error(f"Failed to parse YAML configuration file '{config_path}': {e}")
                    raise yaml.YAMLError(f"Malformed YAML in configuration file '{config_path}': {e}") from e
        except FileNotFoundError:
            logger.error(f"Configuration file not found: {full_path}")
            raise FileNotFoundError(f"Configuration file not found: {config_path}") from None
        except PermissionError as e:
            logger.error(f"Permission denied reading configuration file '{config_path}': {e}")
            raise PermissionError(f"Cannot read configuration file '{config_path}': permission denied") from e
        except OSError as e:
            logger.error(f"OS error accessing configuration file '{config_path}': {e}")
            raise OSError(f"Error accessing configuration file '{config_path}': {e}") from e

    def _create_agent(self, agent_name: str) -> Agent:
        """
        Dynamically create an agent from configuration.
        
        Uses caching to avoid recreating the same agent multiple times.
        
        Args:
            agent_name: Name of the agent as defined in agents_config.
            
        Returns:
            Agent instance configured according to the YAML configuration.
            
        Raises:
            KeyError: When agent_name is not found in agents_config.
            ValueError: When agent configuration is invalid or missing required fields.
            TypeError: When agent configuration has incorrect types.
        """
        if agent_name in self._agent_cache:
            return self._agent_cache[agent_name]

        # Validate agent exists in config
        if agent_name not in self.agents_config:
            error_msg = f"Agent '{agent_name}' not found in agents configuration"
            logger.error(error_msg)
            raise KeyError(error_msg)
        
        # Validate agent config is not empty
        agent_config = self.agents_config[agent_name]
        if not agent_config or not isinstance(agent_config, dict):
            error_msg = f"Invalid configuration for agent '{agent_name}': configuration must be a non-empty dictionary"
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        # Validate required fields in agent config
        required_fields = ["role", "goal", "backstory"]
        missing_fields = [field for field in required_fields if field not in agent_config or not agent_config[field]]
        if missing_fields:
            error_msg = f"Agent '{agent_name}' configuration missing required fields: {', '.join(missing_fields)}"
            logger.error(error_msg)
            raise ValueError(error_msg)

        try:
            agent_obj = Agent(config=agent_config, verbose=True)
            self._agent_cache[agent_name] = agent_obj
            logger.debug(f"Successfully created agent: {agent_name}")
            return agent_obj
        except TypeError as e:
            error_msg = f"Type error creating agent '{agent_name}': invalid configuration types - {e}"
            logger.error(error_msg)
            raise TypeError(error_msg) from e
        except ValueError as e:
            error_msg = f"Invalid configuration for agent '{agent_name}': {e}"
            logger.error(error_msg)
            raise ValueError(error_msg) from e
        except Exception as e:
            error_msg = f"Unexpected error creating agent '{agent_name}': {e}"
            logger.error(error_msg)
            raise RuntimeError(error_msg) from e

    def _process_task_config(self, task_name: str) -> Dict[str, Any]:
        """
        Process task configuration by removing agent reference.
        
        The agent reference is removed because agents are assigned separately
        when creating tasks.
        
        Args:
            task_name: Name of the task as defined in tasks_config.
            
        Returns:
            Dictionary containing task configuration without agent reference.
            
        Raises:
            KeyError: When task_name is not found in tasks_config.
            ValueError: When task configuration is invalid or missing required fields.
        """
        # Validate task exists in config
        if task_name not in self.tasks_config:
            error_msg = f"Task '{task_name}' not found in tasks configuration"
            logger.error(error_msg)
            raise KeyError(error_msg)
        
        # Validate task config is not empty
        task_config = self.tasks_config[task_name]
        if not task_config or not isinstance(task_config, dict):
            error_msg = f"Invalid configuration for task '{task_name}': configuration must be a non-empty dictionary"
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        # Create a copy to avoid modifying the original config
        try:
            task_config = task_config.copy()
        except AttributeError as e:
            error_msg = f"Cannot copy task configuration for '{task_name}': {e}"
            logger.error(error_msg)
            raise ValueError(error_msg) from e
        
        # Remove agent reference if present (agents are assigned separately)
        if "agent" in task_config:
            del task_config["agent"]
        
        # Validate required fields in task config
        required_fields = ["description", "expected_output"]
        missing_fields = [field for field in required_fields if field not in task_config or not task_config[field]]
        if missing_fields:
            error_msg = f"Task '{task_name}' configuration missing required fields: {', '.join(missing_fields)}"
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        return task_config

    def _create_task(
        self, task_name: str, agent_name: str, output_file: Optional[str] = None, **kwargs: Any
    ) -> Task:
        """
        Dynamically create a task from configuration.
        
        Args:
            task_name: Name of the task as defined in tasks_config.
            agent_name: Name of the agent to assign to this task.
            output_file: Optional path to file where task output should be saved.
            **kwargs: Additional keyword arguments to pass to Task constructor.
            
        Returns:
            Task instance configured with the specified agent and output file.
            
        Raises:
            KeyError: When task_name or agent_name is not found in configs.
            ValueError: When task configuration is invalid or missing required fields.
            TypeError: When task configuration has incorrect types.
        """
        try:
            # Process and validate task configuration
            task_config = self._process_task_config(task_name)
        except (KeyError, ValueError) as e:
            # Re-raise config validation errors
            raise

        # Validate agent exists before creating task
        if agent_name not in self.agents_config:
            error_msg = f"Agent '{agent_name}' not found in agents configuration (required for task '{task_name}')"
            logger.error(error_msg)
            raise KeyError(error_msg)

        try:
            # Create agent (this will validate agent config)
            agent = self._create_agent(agent_name)
        except (KeyError, ValueError, TypeError) as e:
            # Re-raise agent creation errors with context
            error_msg = f"Failed to create agent '{agent_name}' for task '{task_name}': {e}"
            logger.error(error_msg)
            raise

        # Prepare task kwargs
        task_kwargs = {"config": task_config, "agent": agent}

        if output_file:
            # Validate output_file is a string if provided
            if not isinstance(output_file, str):
                error_msg = f"Invalid output_file type for task '{task_name}': expected str, got {type(output_file).__name__}"
                logger.error(error_msg)
                raise TypeError(error_msg)
            task_kwargs["output_file"] = output_file

        # Merge additional kwargs to allow callers to override or extend task configuration
        task_kwargs.update(kwargs)

        try:
            task_obj = Task(**task_kwargs)
            logger.debug(f"Successfully created task: {task_name} with agent: {agent_name}")
            return task_obj
        except TypeError as e:
            error_msg = f"Type error creating task '{task_name}': invalid configuration types - {e}"
            logger.error(error_msg)
            raise TypeError(error_msg) from e
        except ValueError as e:
            error_msg = f"Invalid configuration for task '{task_name}': {e}"
            logger.error(error_msg)
            raise ValueError(error_msg) from e
        except Exception as e:
            error_msg = f"Unexpected error creating task '{task_name}': {e}"
            logger.error(error_msg)
            raise RuntimeError(error_msg) from e

    # Agent methods delegate to _create_agent to enable config-driven agent creation
    # from YAML files rather than hardcoding agent definitions
    @agent
    def openai_research_agent(self) -> Agent:
        return self._create_agent("openai_research_agent")

    @agent
    def deepseek_research_agent(self) -> Agent:
        return self._create_agent("deepseek_research_agent")

    @agent
    def gemini_research_agent(self) -> Agent:
        return self._create_agent("gemini_research_agent")

    @agent
    def research_manager(self) -> Agent:
        return self._create_agent("research_manager")

    @agent
    def youtube_script_writer(self) -> Agent:
        return self._create_agent("youtube_script_writer")

    @agent
    def youtube_seo_specialist(self) -> Agent:
        return self._create_agent("youtube_seo_specialist")

    @agent
    def youtube_title_writer(self) -> Agent:
        return self._create_agent("youtube_title_writer")

    @agent
    def youtube_description_writer(self) -> Agent:
        return self._create_agent("youtube_description_writer")

    @agent
    def image_prompt_generator(self) -> Agent:
        return self._create_agent("image_prompt_generator")

    # Task methods delegate to _create_task to enable config-driven task creation
    # from YAML files and allow dynamic customization based on product context
    @task
    def openai_research(self) -> Task:
        return self._create_task(
            "openai_research",
            "openai_research_agent",
            output_file=str(Path(get_output_dir()) / OUTPUT_FILE_OPENAI_RESEARCH),
        )

    @task
    def deepseek_research(self) -> Task:
        return self._create_task(
            "deepseek_research",
            "deepseek_research_agent",
            output_file=str(Path(get_output_dir()) / OUTPUT_FILE_DEEPSEEK_RESEARCH),
        )

    @task
    def gemini_research(self) -> Task:
        return self._create_task(
            "gemini_research",
            "gemini_research_agent",
            output_file=str(Path(get_output_dir()) / OUTPUT_FILE_GEMINI_RESEARCH),
        )

    @task
    def final_report(self) -> Task:
        return self._create_task(
            "final_report",
            "research_manager",
            output_file=str(Path(get_output_dir()) / OUTPUT_FILE_FINAL_REPORT),
        )

    @task
    def script_writing_task(self) -> Task:
        return self._create_task(
            "script_writing_task",
            "youtube_script_writer",
            output_file=str(Path(get_output_dir()) / OUTPUT_FILE_SCRIPT),
        )

    @task
    def keywords_task(self) -> Task:
        return self._create_task(
            "keywords_task",
            "youtube_seo_specialist",
            output_file=str(Path(get_output_dir()) / OUTPUT_FILE_KEYWORDS),
        )

    @task
    def title_task(self) -> Task:
        return self._create_task(
            "title_task",
            "youtube_title_writer",
            output_file=str(Path(get_output_dir()) / OUTPUT_FILE_TITLE),
        )

    @task
    def description_task(self) -> Task:
        task_config = self._process_task_config("description_task")

        # Enrich description task with affiliate link info so the description writer
        # can automatically include affiliate links in YouTube descriptions
        # Note: product_name will be set by crew() method before tasks are created
        if self.product_name:
            from .tools.affiliate_link_tool import affiliate_link_search_tool

            affiliate_info = affiliate_link_search_tool(self.product_name)
            if "No affiliate link found" not in affiliate_info:
                task_config["description"] = (
                    task_config.get("description", "")
                    + f"\n\n**AFFILIATE LINK FOR THIS PRODUCT:**\n{affiliate_info}\n\nYou MUST use this exact affiliate link URL in your description with a compelling CTA."
                )
            else:
                task_config["description"] = (
                    task_config.get("description", "")
                    + f"\n\n**WARNING:** No affiliate link found in database for {self.product_name}. Please add one to the database first."
                )

            # Enrich description task with relevant URLs so the description writer
            # can include contextual links to related content in YouTube descriptions
            from .constants import MAX_URLS_PER_PRODUCT
            from .tools.url_tool import url_search_tool

            url_info = url_search_tool(self.product_name, max_urls=MAX_URLS_PER_PRODUCT)
            if "No relevant URLs found" not in url_info:
                task_config["description"] = (
                    task_config.get("description", "")
                    + f"\n\n**RELEVANT URLs FOR THIS PRODUCT:**\n{url_info}"
                )

        return Task(
            config=task_config,
            agent=self.youtube_description_writer(),
            output_file=str(Path(get_output_dir()) / OUTPUT_FILE_DESCRIPTION),
        )

    @task
    def image_prompt_generation_task(self) -> Task:
        return self._create_task(
            "image_prompt_generation_task",
            "image_prompt_generator",
            output_file=str(Path(get_output_dir()) / OUTPUT_FILE_IMAGE_PROMPTS),
        )

    @agent
    def image_generator(self) -> Agent:
        return self._create_agent("image_generator")

    @task
    def image_generation_task(self) -> Task:
        return Task(
            config=self.tasks_config["image_generation_task"],
            agent=self.image_generator(),
            tools=[DalleImageGeneratorTool()],
            output_file=str(Path(get_output_dir()) / OUTPUT_FILE_IMAGE_GENERATION_REPORT),
        )

    @crew
    def crew(self) -> Crew:
        """Creates the YoutubeProductCrew crew"""
        # Define execution order: research agents run first to gather information,
        # then manager synthesizes, followed by content creation tasks that depend
        # on research results
        agents = [
            self.openai_research_agent(),
            self.deepseek_research_agent(),
            self.gemini_research_agent(),
            self.research_manager(),
            self.youtube_script_writer(),
            self.youtube_seo_specialist(),
            self.youtube_title_writer(),
            self.youtube_description_writer(),
            self.image_prompt_generator(),
            self.image_generator(),
        ]

        tasks = [
            self.openai_research(),
            self.deepseek_research(),
            self.gemini_research(),
            self.final_report(),
            self.script_writing_task(),
            self.keywords_task(),
            self.title_task(),
            self.description_task(),
            self.image_prompt_generation_task(),
            self.image_generation_task(),
        ]

        return Crew(
            agents=agents,
            tasks=tasks,
            process=Process.sequential,
            verbose=True,
        )
