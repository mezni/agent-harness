import asyncio
import json
from datetime import UTC, datetime
from typing import Any

from jsonschema.exceptions import ValidationError as JsonSchemaValidationError

from agent_harness.core.contracts.model_client import ModelClient
from agent_harness.core.execution.context import AgentExecutionContext
from agent_harness.core.execution.results import (
    AgentExecutionResult,
    ExecutionStatus,
)
from agent_harness.core.validation.json_schema import validate_json_schema
from agent_harness.domains.agents.definitions.schema import AgentDefinition
from agent_harness.infrastructure.agent_frameworks.langgraph.graph import (
    build_agent_graph,
)


def _expects_structured_output(schema: dict[str, Any]) -> bool:
    schema_type = schema.get("type")

    if isinstance(schema_type, str):
        return schema_type in {"object", "array"}

    if isinstance(schema_type, list):
        return any(item in {"object", "array"} for item in schema_type)

    return "properties" in schema or "items" in schema


class LangGraphAgentExecutor:
    def __init__(self, model_client: ModelClient) -> None:
        self._model_client = model_client
        self._active_tasks: dict[str, asyncio.Task] = {}

    async def execute(
        self,
        definition: AgentDefinition,
        instructions: str,
        context: AgentExecutionContext,
    ) -> AgentExecutionResult:
        started_at = datetime.now(UTC)
        execution_id = str(context.execution_id)

        try:
            validate_json_schema(context.input_data, definition.input_schema)
            user_prompt = json.dumps(
                context.input_data,
                ensure_ascii=False,
                separators=(",", ":"),
            )
        except (JsonSchemaValidationError, TypeError, ValueError):
            return AgentExecutionResult(
                execution_id=context.execution_id,
                agent_id=context.agent_id,
                agent_version=context.agent_version,
                status=ExecutionStatus.FAILED,
                error_code="INPUT_VALIDATION_FAILED",
                error_message="Agent input failed schema validation.",
                started_at=started_at,
            )

        graph = build_agent_graph(
            self._model_client,
            tenant_id=context.identity.tenant_id,
            execution_id=context.execution_id,
            agent_id=definition.id,
        )

        state = {
            "system_prompt": instructions,
            "user_prompt": user_prompt,
            "model_id": definition.model.model_id,
            "temperature": definition.model.temperature,
            "max_tokens": definition.limits.max_tokens,
            "response": "",
            "input_tokens": None,
            "output_tokens": None,
        }

        task = asyncio.create_task(
            graph.ainvoke(
                state,
                config={
                    "recursion_limit": max(
                        2,
                        definition.limits.max_iterations + 1,
                    )
                },
            )
        )

        self._active_tasks[execution_id] = task

        try:
            result = await asyncio.wait_for(
                task,
                timeout=definition.limits.max_execution_seconds,
            )

            content = result["response"]

            if _expects_structured_output(definition.output_schema):
                try:
                    structured_output = json.loads(content)
                    validate_json_schema(
                        structured_output,
                        definition.output_schema,
                    )
                except (json.JSONDecodeError, JsonSchemaValidationError):
                    return AgentExecutionResult(
                        execution_id=context.execution_id,
                        agent_id=context.agent_id,
                        agent_version=context.agent_version,
                        status=ExecutionStatus.FAILED,
                        error_code="OUTPUT_VALIDATION_FAILED",
                        error_message="Agent output failed schema validation.",
                        started_at=started_at,
                        completed_at=datetime.now(UTC),
                    )

            return AgentExecutionResult(
                execution_id=context.execution_id,
                agent_id=context.agent_id,
                agent_version=context.agent_version,
                status=ExecutionStatus.SUCCEEDED,
                output={"content": content},
                started_at=started_at,
                completed_at=datetime.now(UTC),
            )

        except TimeoutError:
            task.cancel()

            return AgentExecutionResult(
                execution_id=context.execution_id,
                agent_id=context.agent_id,
                agent_version=context.agent_version,
                status=ExecutionStatus.TIMED_OUT,
                error_code="EXECUTION_TIMEOUT",
                error_message="Agent execution exceeded its time limit.",
                started_at=started_at,
                completed_at=datetime.now(UTC),
            )

        except asyncio.CancelledError:
            raise

        except Exception:
            # Do not expose provider or framework exception details.
            return AgentExecutionResult(
                execution_id=context.execution_id,
                agent_id=context.agent_id,
                agent_version=context.agent_version,
                status=ExecutionStatus.FAILED,
                error_code="AGENT_EXECUTION_FAILED",
                error_message="Agent execution failed.",
                started_at=started_at,
                completed_at=datetime.now(UTC),
            )

        finally:
            self._active_tasks.pop(execution_id, None)

    async def cancel(self, execution_id: str) -> None:
        task = self._active_tasks.get(execution_id)

        if task and not task.done():
            task.cancel()
