from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task
import os


@CrewBase
class QaChallengerCrew:
    """QA Requirement Challenger + Test Planner Crew"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    def __init__(self) -> None:
        self.gemini_llm = LLM(
            model="gemini/gemini-2.5-pro",
            temperature=0.3,
            api_key=os.getenv("GOOGLE_API_KEY")
        )

    @agent
    def requirement_challenger(self) -> Agent:
        return Agent(
            config=self.agents_config["requirement_challenger"],
            verbose=True,
            llm=self.gemini_llm
        )

    @agent
    def qa_planner(self) -> Agent:
        return Agent(
            config=self.agents_config["qa_planner"],
            verbose=True,
            llm=self.gemini_llm
        )

    @task
    def challenge_requirement(self) -> Task:
        return Task(
            config=self.tasks_config["challenge_requirement"],
        )

    @task
    def create_test_plan(self) -> Task:
        return Task(
            config=self.tasks_config["create_test_plan"],
        )

    @agent
    def test_case_writer(self) -> Agent:
        return Agent(
            config=self.agents_config["test_case_writer"],
            verbose=True,
            llm=self.gemini_llm
        )

    @agent
    def playwright_generator(self) -> Agent:
        return Agent(
            config=self.agents_config["playwright_generator"],
            verbose=True,
            llm=self.gemini_llm
        )

    @task
    def write_test_cases(self) -> Task:
        return Task(
            config=self.tasks_config["write_test_cases"],
        )

    @task
    def generate_playwright_scripts(self) -> Task:
        return Task(
            config=self.tasks_config["generate_playwright_scripts"],
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
