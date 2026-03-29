from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from flight_agent.tools.custom_tool import apify_flights_tool, TAVILY_MCP_URL
# If you want to run a snippet of code before or after the crew starts,
# you can use the @before_kickoff and @after_kickoff decorators
# https://docs.crewai.com/concepts/crews#example-crew-class-with-decorators

@CrewBase
class FlightAgent():
    """FlightAgent crew"""

    agents: list[BaseAgent]
    tasks: list[Task]
    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"


    @agent
    def flight_manager(self) -> Agent:
        return Agent(
            config=self.agents_config['flight_manager'], # type: ignore[index]
            allow_delegation = True,
            verbose=True
        )

    @agent
    def flight_scraper(self) -> Agent:
        return Agent(
            config=self.agents_config['flight_scraper'], # type: ignore[index]
            tools = [apify_flights_tool],
            allow_delegation = False,
            verbose=True
        )

    @agent
    def web_researcher(self) -> Agent:
        return Agent(
            config=self.agents_config['web_researcher'], # type: ignore[index]
            mcps = [TAVILY_MCP_URL],
            allow_delegation = False,
            verbose=True
        )

    # To learn more about structured task outputs,
    # task dependencies, and task callbacks, check out the documentation:
    # https://docs.crewai.com/concepts/tasks#overview-of-a-task
    @task
    def scrape_flights_task(self) -> Task:
        return Task(
            config=self.tasks_config['scrape_flights_task'], # type: ignore[index]
        )

    @task
    def web_research_task(self) -> Task:
        return Task(
            config=self.tasks_config['web_research_task'] # type: ignore[index]
        )
    @task
    def synthesise_recommendations_task(self) -> Task:
        return Task(
            config=self.tasks_config['synthesise_recommendations_task'], # type: ignore[index]
            output_file = "recommendation.md"

        )


    @crew
    def crew(self) -> Crew:
        """Creates the FlightAg crew"""
        # To learn how to add knowledge sources to your crew, check out the documentation:
        # https://docs.crewai.com/concepts/knowledge#what-is-knowledge

        return Crew(
            agents=[self.flight_scraper(), self.web_researcher()], # Automatically created by the @agent decorator
            tasks=self.tasks, # Automatically created by the @task decorator
            process=Process.hierarchical,
            manager_agent = self.flight_manager(),
            verbose=True,
            # process=Process.hierarchical, # In case you wanna use that instead https://docs.crewai.com/how-to/Hierarchical/
        )
