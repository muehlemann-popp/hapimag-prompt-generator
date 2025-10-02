#!/usr/bin/env python3
"""
System Prompt Generator for Hapimag AI Concierge (Magi)

This script reads instructions from an Excel file and generates a structured system prompt
for the LLM-based AI concierge.

Input: skill-card.xlsx with two sheets:
  1. General Chat Instructions - General behavior instructions
  2. Specific Chat Capabilities - Specific skills and capabilities

Output: system_prompt.md - Markdown file with the complete system prompt
"""

import openpyxl
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any


def read_general_instructions(sheet) -> List[Dict[str, Any]]:
    """
    Read general chat instructions from the sheet.

    Returns instructions where column K (Include in system prompt) = "Yes"
    Extracts: Title (col E), Goal/Instruction (col F)
    """
    instructions = []

    # Row 4 has headers, data starts at row 5
    for row in sheet.iter_rows(min_row=5, values_only=False):
        # Column K is index 10 (0-based)
        include_cell = row[10]  # Column K

        if include_cell.value and str(include_cell.value).strip().lower() == "yes":
            title = row[4].value if row[4].value else ""  # Column E
            instruction = row[5].value if row[5].value else ""  # Column F

            if title or instruction:
                instructions.append({
                    "title": str(title).strip() if title else "",
                    "instruction": str(instruction).strip() if instruction else ""
                })

    return instructions


def read_specific_capabilities(sheet) -> List[Dict[str, Any]]:
    """
    Read specific chat capabilities from the sheet.

    Returns capabilities where column J (Include in system prompt) = "Yes"
    Extracts: User Intent (col E), User Prompt Examples (col F),
              Tool to use (col K), Decision Logic (col O)
    """
    capabilities = []

    # Row 3 has headers, data starts at row 4
    for row in sheet.iter_rows(min_row=4, values_only=False):
        # Column J is index 9 (0-based)
        include_cell = row[9]  # Column J

        if include_cell.value and str(include_cell.value).strip().lower() == "yes":
            user_intent = row[4].value if row[4].value else ""  # Column E
            prompt_examples = row[5].value if row[5].value else ""  # Column F
            tool_to_use = row[10].value if row[10].value else ""  # Column K
            decision_logic = row[14].value if row[14].value else ""  # Column O

            capabilities.append({
                "user_intent": str(user_intent).strip() if user_intent else "",
                "prompt_examples": str(prompt_examples).strip() if prompt_examples else "",
                "tool_to_use": str(tool_to_use).strip() if tool_to_use else "",
                "decision_logic": str(decision_logic).strip() if decision_logic else ""
            })

    return capabilities


def generate_system_prompt(general_instructions: List[Dict[str, Any]],
                          specific_capabilities: List[Dict[str, Any]]) -> str:
    """
    Generate the system prompt from collected instructions and capabilities.
    """
    prompt_parts = []

    # Header
    prompt_parts.append("# Hapimag AI Concierge (Magi) - System Prompt")
    prompt_parts.append(f"\nGenerated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # General Instructions Section
    prompt_parts.append("## General Instructions\n")

    for instr in general_instructions:
        if instr["title"]:
            prompt_parts.append(f"### {instr['title']}\n")
        if instr["instruction"]:
            prompt_parts.append(f"{instr['instruction']}\n")

    # Specific Capabilities Section
    if specific_capabilities:
        prompt_parts.append("\n## Specific Chat Capabilities\n")
        prompt_parts.append("You have the following specific capabilities to handle user requests:\n")

        for i, cap in enumerate(specific_capabilities, 1):
            prompt_parts.append(f"\n### Capability {i}\n")

            if cap["user_intent"]:
                prompt_parts.append(f"**User Intent:** {cap['user_intent']}\n")

            if cap["prompt_examples"]:
                prompt_parts.append(f"**Example Prompts:** {cap['prompt_examples']}\n")

            if cap["tool_to_use"]:
                prompt_parts.append(f"**Tool to Use:** `{cap['tool_to_use']}`\n")

            if cap["decision_logic"]:
                prompt_parts.append(f"**Decision Logic:**\n{cap['decision_logic']}\n")

    return "\n".join(prompt_parts)


def main():
    """Main execution function."""
    # File paths
    excel_file = Path(__file__).parent / "skill-card.xlsx"
    output_file = Path(__file__).parent / "system_prompt.md"

    # Check if Excel file exists
    if not excel_file.exists():
        print(f"Error: Excel file not found at {excel_file}")
        return

    print(f"Reading Excel file: {excel_file}")

    # Load workbook
    wb = openpyxl.load_workbook(excel_file, data_only=True)

    # Read General Chat Instructions
    print("Processing 'General Chat Instructions' sheet...")
    general_sheet = wb["General Chat Instructions"]
    general_instructions = read_general_instructions(general_sheet)
    print(f"  Found {len(general_instructions)} general instructions")

    # Read Specific Chat Capabilities
    print("Processing 'Specific Chat Capabilities' sheet...")
    specific_sheet = wb["Specific Chat Capabilities"]
    specific_capabilities = read_specific_capabilities(specific_sheet)
    print(f"  Found {len(specific_capabilities)} specific capabilities")

    # Generate system prompt
    print("\nGenerating system prompt...")
    system_prompt = generate_system_prompt(general_instructions, specific_capabilities)

    # Write to file
    output_file.write_text(system_prompt, encoding="utf-8")
    print(f"\nSystem prompt generated successfully!")
    print(f"Output saved to: {output_file}")
    print(f"\nPreview (first 500 characters):")
    print("-" * 80)
    print(system_prompt[:500] + "...")
    print("-" * 80)


if __name__ == "__main__":
    main()
