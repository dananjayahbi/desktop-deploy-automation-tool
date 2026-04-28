"""Selects and dispatches the correct deployment scenario."""

from typing import Optional
from .session import DeploymentSession
from .pipeline_controller import PipelineController
from scenarios.base_scenario import BaseScenario
from scenarios.nextjs_fresh_deploy import NextJSFreshDeploy
from scenarios.django_fresh_deploy import DjangoFreshDeploy
from scenarios.nextjs_update import NextJSUpdate
from scenarios.django_update import DjangoUpdate


class WorkflowManager:
    """Decision-making bridge between UI and execution engine."""

    SCENARIO_REGISTRY = {
        "nextjs_fresh": NextJSFreshDeploy,
        "django_fresh": DjangoFreshDeploy,
        "nextjs_update": NextJSUpdate,
        "django_update": DjangoUpdate,
    }

    def __init__(self):
        self.pipeline_controller: Optional[PipelineController] = None

    def get_scenario_names(self) -> dict:
        """Return dict of scenario_id -> display name."""
        return {
            "nextjs_fresh": "Fresh NextJS Deploy",
            "django_fresh": "Fresh Django Deploy",
            "nextjs_update": "NextJS App Update",
            "django_update": "Django App Update",
        }

    def prepare_session(self, session: DeploymentSession) -> DeploymentSession:
        """Instantiate the correct scenario and populate session steps."""
        scenario_class = self.SCENARIO_REGISTRY.get(session.scenario_id)
        if not scenario_class:
            raise ValueError(f"Unknown scenario: {session.scenario_id}")

        scenario: BaseScenario = scenario_class()
        session.scenario_name = scenario.name
        session.steps = scenario.get_step_list(session.app_config)
        return session

    def start_execution(self, session: DeploymentSession,
                        output_callback=None,
                        step_callback=None,
                        status_callback=None,
                        troubleshoot_callback=None) -> None:
        """Begin pipeline execution in a background thread."""
        self.pipeline_controller = PipelineController(
            session=session,
            output_callback=output_callback,
            step_callback=step_callback,
            status_callback=status_callback,
            troubleshoot_callback=troubleshoot_callback,
        )
        self.pipeline_controller.start()

    def cancel_execution(self) -> None:
        """Cancel the running pipeline."""
        if self.pipeline_controller:
            self.pipeline_controller.cancel()

    def is_running(self) -> bool:
        return self.pipeline_controller is not None and self.pipeline_controller.is_running()