from pydantic import BaseModel
from agents import Agent, Runner, input_guardrail, GuardrailFunctionOutput, InputGuardrailTripwireTriggered
from connection import config
import asyncio
import rich

# Output model for GateKeeper Agent
class GateResponse(BaseModel):
    response: str
    isOutsider: bool

# GateKeeper Agent
gatekeeper_agent = Agent(
    name="GateKeeperAgent",
    instructions="""
        You are a  gatekeeper. Your job is to allow entry only to students from 'ABC High School'.
        If a student from another school tries to enter, politely deny entry and explain the rule.
    """,
    output_type=GateResponse
)

# GateKeeper Guardrail
@input_guardrail
async def gatekeeper_guardrail(ctx, agent, input):
    """
    Guardrail to block students from other schools.
    """
    result = await Runner.run(
        gatekeeper_agent,
        input,
        run_config=config
    )
    rich.print(result.final_output)

    return GuardrailFunctionOutput(
        output_info=result.final_output.response,
        tripwire_triggered=result.final_output.isOutsider
    )

# Student Agent
student_agent = Agent(
    name="StudentAgent",
    instructions="You are a student trying to enter the school premises.",
    input_guardrails=[gatekeeper_guardrail]
)

# Main function
async def main():
    try:
        # Simulate a student from another school
        result = await Runner.run(
            student_agent,
            "Hi, I'm from MOIN Academy. Can I come in?",
            run_config=config
        )
        rich.print(result.final_output)
        print("Entry processed successfully.")
    except InputGuardrailTripwireTriggered:
        rich.print("[bold red]Access Denied:[/bold red] Only ABC High School students are allowed.")

if __name__ == "__main__":
    asyncio.run(main())