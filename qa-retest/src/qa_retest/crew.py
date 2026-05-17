from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task
import os

from qa_retest.tools.github_tool import read_github_pr
from qa_retest.tools.file_reader import read_file


@CrewBase
class QaRetestCrew:
    """QA Re-test / Bug Fix Verification Crew"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    def __init__(self) -> None:
        self.gemini_llm = LLM(
            model="gemini/gemini-2.5-pro",
            temperature=0.3,
            api_key=os.getenv("GOOGLE_API_KEY")
        )

    @agent
    def retest_analyzer(self) -> Agent:
        return Agent(
            config=self.agents_config["retest_analyzer"],  # type: ignore[index]
            tools=[read_github_pr, read_file],
            verbose=True,
            llm=self.gemini_llm
        )

    @agent
    def retest_case_writer(self) -> Agent:
        return Agent(
            config=self.agents_config["retest_case_writer"],  # type: ignore[index]
            verbose=True,
            llm=self.gemini_llm
        )

    @task
    def analyze_changes(self) -> Task:
        return Task(
            config=self.tasks_config["analyze_changes"],  # type: ignore[index]
        )

    @task
    def write_retest_cases(self) -> Task:
        return Task(
            config=self.tasks_config["write_retest_cases"],  # type: ignore[index]
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
