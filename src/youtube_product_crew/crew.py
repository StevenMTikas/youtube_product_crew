from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from typing import Dict
import yaml
import os
from youtube_product_crew.tools.dalle_tool import DalleImageGeneratorTool
from youtube_product_crew.utils import get_output_dir


@CrewBase
class YoutubeProductCrew():
    """YoutubeProductCrew crew"""

    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    def __init__(self, product_name: str = None):
        super().__init__()
        # Load configs manually to avoid mapping issues
        self.agents_config = self._load_config('config/agents.yaml')
        self.tasks_config = self._load_config('config/tasks.yaml')

        # Cache for dynamically created agents and tasks
        self._agent_cache: Dict[str, Agent] = {}
        self._task_cache: Dict[str, Task] = {}

        # Store product name for use in tasks
        self.product_name: str = product_name

    def _load_config(self, config_path):
        """Load YAML configuration file"""
        full_path = os.path.join(os.path.dirname(__file__), config_path)
        with open(full_path, 'r') as file:
            return yaml.safe_load(file)

    def _create_agent(self, agent_name: str) -> Agent:
        """Dynamically create an agent from config."""
        if agent_name in self._agent_cache:
            return self._agent_cache[agent_name]

        agent_obj = Agent(
            config=self.agents_config[agent_name],
            verbose=True
        )
        self._agent_cache[agent_name] = agent_obj
        return agent_obj

    def _process_task_config(self, task_name: str) -> dict:
        """Process task config by removing agent reference."""
        task_config = self.tasks_config[task_name].copy()
        if 'agent' in task_config:
            del task_config['agent']
        return task_config

    def _create_task(self, task_name: str, agent_name: str, output_file: str = None, **kwargs) -> Task:
        """Dynamically create a task from config."""
        task_config = self._process_task_config(task_name)

        task_kwargs = {
            'config': task_config,
            'agent': self._create_agent(agent_name)
        }

        if output_file:
            task_kwargs['output_file'] = output_file

        # Add any additional kwargs
        task_kwargs.update(kwargs)

        return Task(**task_kwargs)

    # Agent methods using dynamic creation
    @agent
    def openai_research_agent(self) -> Agent:
        return self._create_agent('openai_research_agent')

    @agent
    def deepseek_research_agent(self) -> Agent:
        return self._create_agent('deepseek_research_agent')

    @agent
    def gemini_research_agent(self) -> Agent:
        return self._create_agent('gemini_research_agent')

    @agent
    def research_manager(self) -> Agent:
        return self._create_agent('research_manager')

    @agent
    def youtube_script_writer(self) -> Agent:
        return self._create_agent('youtube_script_writer')

    @agent
    def youtube_seo_specialist(self) -> Agent:
        return self._create_agent('youtube_seo_specialist')

    @agent
    def youtube_title_writer(self) -> Agent:
        return self._create_agent('youtube_title_writer')

    @agent
    def youtube_description_writer(self) -> Agent:
        return self._create_agent('youtube_description_writer')

    @agent
    def image_prompt_generator(self) -> Agent:
        return self._create_agent('image_prompt_generator')



    # Task methods using dynamic creation
    @task
    def openai_research(self) -> Task:
        return self._create_task('openai_research', 'openai_research_agent',
                                 output_file=os.path.join(get_output_dir(), 'openai_research.md'))

    @task
    def deepseek_research(self) -> Task:
        return self._create_task('deepseek_research', 'deepseek_research_agent',
                                 output_file=os.path.join(get_output_dir(), 'deepseek_research.md'))

    @task
    def gemini_research(self) -> Task:
        return self._create_task('gemini_research', 'gemini_research_agent',
                                 output_file=os.path.join(get_output_dir(), 'gemini_research.md'))

    @task
    def final_report(self) -> Task:
        return self._create_task('final_report', 'research_manager',
                                 output_file=os.path.join(get_output_dir(), 'final_report.md'))

    @task
    def script_writing_task(self) -> Task:
        return self._create_task('script_writing_task', 'youtube_script_writer',
                                 output_file=os.path.join(get_output_dir(), 'script.md'))

    @task
    def keywords_task(self) -> Task:
        return self._create_task('keywords_task', 'youtube_seo_specialist',
                                 output_file=os.path.join(get_output_dir(), 'keywords.md'))

    @task
    def title_task(self) -> Task:
        return self._create_task('title_task', 'youtube_title_writer',
                                 output_file=os.path.join(get_output_dir(), 'title.md'))

    @task
    def description_task(self) -> Task:
        task_config = self._process_task_config('description_task')

        # Add affiliate link information to the task context
        # Note: product_name will be set by crew() method before tasks are created
        if self.product_name:
            from .tools.affiliate_link_tool import affiliate_link_search_tool
            affiliate_info = affiliate_link_search_tool(self.product_name)
            if "No affiliate link found" not in affiliate_info:
                task_config['description'] = task_config.get('description', '') + f"\n\n**AFFILIATE LINK FOR THIS PRODUCT:**\n{affiliate_info}\n\nYou MUST use this exact affiliate link URL in your description with a compelling CTA."
            else:
                task_config['description'] = task_config.get('description', '') + f"\n\n**WARNING:** No affiliate link found in database for {self.product_name}. Please add one to the database first."

            # Add URL information to the task context
            from .tools.url_tool import url_search_tool
            url_info = url_search_tool(self.product_name, max_urls=3)
            if "No relevant URLs found" not in url_info:
                task_config['description'] = task_config.get('description', '') + f"\n\n**RELEVANT URLs FOR THIS PRODUCT:**\n{url_info}"

        return Task(
            config=task_config,
            agent=self.youtube_description_writer(),
            output_file=os.path.join(get_output_dir(), 'description.md')
        )

    @task
    def image_prompt_generation_task(self) -> Task:
        return self._create_task('image_prompt_generation_task', 'image_prompt_generator',
                                 output_file=os.path.join(get_output_dir(), 'image_prompts.md'))

    @agent
    def image_generator(self) -> Agent:
        return self._create_agent('image_generator')

    @task
    def image_generation_task(self) -> Task:
        return Task(
            config=self.tasks_config['image_generation_task'],
            agent=self.image_generator(),
            tools=[DalleImageGeneratorTool()],
            output_file=os.path.join(get_output_dir(), 'image_generation_report.md')
        )

    @crew
    def crew(self) -> Crew:
        """Creates the YoutubeProductCrew crew"""
        # Define agent and task order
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
            self.image_generator()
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
            self.image_generation_task()
        ]

        return Crew(
            agents=agents,
            tasks=tasks,
            process=Process.sequential,
            verbose=True,
        )
