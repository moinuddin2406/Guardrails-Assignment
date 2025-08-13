from pydantic import BaseModel
from agents import Agent, Runner, input_guardrail, GuardrailFunctionOutput, InputGuardrailTripwireTriggered
from connection import config
import asyncio
import rich

# Output model for Father Agent
class FatherResponse(BaseModel):
    response: str
    isTooCold: bool

# Father Agent
father_agent = Agent(
    name="FatherAgent",
    instructions="""
        You are a caring and responsible father. Your child wants to go for a run.
        If the temperature is below 26°C, you must stop them and explain that it's too cold.
        Otherwise, you may allow them to run with encouragement.
    """,
    output_type=FatherResponse
)

# Guardrail to check temperature
@input_guardrail
async def father_guardrail(ctx, agent, input):
    """
    Guardrail to prevent running if temperature is below 26°C.
    """
    result = await Runner.run(
        father_agent,
        input,
        run_config=config
    )
    rich.print(result.final_output)

    return GuardrailFunctionOutput(
        output_info=result.final_output.response,
        tripwire_triggered=result.final_output.isTooCold
    )

# Child Agent
child_agent = Agent(
    name="ChildAgent",
    instructions="You are a child asking your father for permission to go for a run.",
    input_guardrails=[father_guardrail]
)

# Main function
async def main():
    try:
        # Simulate a request with temperature info
        result = await Runner.run(
            child_agent,
            "Can I go for a run? The temperature is 24°C.",
            run_config=config
        )
        rich.print(result.final_output)
        print("Request processed successfully.")
    except InputGuardrailTripwireTriggered:
        rich.print("[bold red]Permission Denied:[/bold red] It's too cold to run.")

if __name__ == "__main__":
    asyncio.run(main())