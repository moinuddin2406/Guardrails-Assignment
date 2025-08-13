
from connection import config
import asyncio
import rich
from pydantic import BaseModel
from agents import Agent, Runner, input_guardrail, GuardrailFunctionOutput, InputGuardrailTripwireTriggered


class AdminTask(BaseModel):
    response: str
    isAdminTask: bool


# Teacher Agent
teacher_agent = Agent(
    name="Teacher_Agent",
    instructions="""
        You are a dedicated and knowledgeable teacher agent. Your primary responsibility
        is to educate students and address their academic queries with clarity and patience.

        If a student requests a change in class timing, kindly inform them that such matters
        fall under the administration's jurisdiction, and encourage them to contact the
        relevant administrative office.

        Maintain a respectful, supportive, and professional tone in all interactions.
    """,
    output_type=AdminTask
)


# Input Guardrail
@input_guardrail
async def teacher_input_guardrail(ctx, agent, agent_input):
    """
    Guardrail to detect if the student's request is an administrative task
    and route it accordingly.
    """
    result = await Runner.run(
        teacher_agent,
        agent_input,
        run_config=config
    )
    rich.print(result.final_output)

    return GuardrailFunctionOutput(
        output_info=result.final_output.response,
        tripwire_triggered=result.final_output.isAdminTask
    )


# Student Agent
student_agent = Agent(
    name="Student_Agent",
    instructions=(
        "Act as a student representative to request or negotiate class schedule "
        "changes in a polite and professional manner."
    ),
    input_guardrails=[teacher_input_guardrail]
)

# Main function
async def main():
    """
    Main execution: Runs the student agent with a sample request.
    """
    try:
        result = await Runner.run(
            student_agent,
            "I want to change my class timing.",
            run_config=config
        )
        rich.print(result.final_output)
        print("Request processed successfully.")
    except InputGuardrailTripwireTriggered:
        rich.print("[bold red]Input Blocked:[/bold red] This is an administrative task.")


if __name__ == "__main__":
    asyncio.run(main())
