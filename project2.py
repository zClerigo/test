# Zidanni Clerigo
# I pledge my honor that I have abided by the Stevens Honor System

#!/usr/bin/env python3
"""
Simple Assembler for Logisim CPU
Converts ARM-like instructions to hex format

Instruction Format (8 bits):
  [7:6] - Opcode (00=ADD, 01=SUB, 10=STR, 11=LDR)
  [5:4] - Destination/Source register (for ALU) or Base register (for MEM)
  [3:2] - Source register 1 / Offset register
  [1:0] - Source register 2 / Data register

Opcodes:
  ADD = 00
  SUB = 01
  STR = 10
  LDR = 11
"""

# Register mapping
REGISTERS = {
    'X0': 0b00,
    'X1': 0b01,
    'X2': 0b10,
    'X3': 0b11,
}

# Opcode mapping
OPCODES = {
    'ADD': 0b00,
    'SUB': 0b01,
    'STR': 0b10,
    'LDR': 0b11,
}


def parse_register(reg_str):
    """Parse a register string and return its binary value."""
    reg = reg_str.strip().strip(',').strip('[').strip(']').upper()
    if reg not in REGISTERS:
        raise ValueError(f"Unknown register: {reg}")
    return REGISTERS[reg]


def assemble_alu(opcode, dest, src1, src2):
    """
    Assemble an ALU instruction (ADD/SUB).
    Format: ADD Xd, Xn, Xm  ->  opcode[7:6] | dest[5:4] | src1[3:2] | src2[1:0]
    """
    instruction = (opcode << 6) | (dest << 4) | (src1 << 2) | src2
    return instruction


def assemble_mem(opcode, data_reg, base_reg, offset_reg):
    """
    Assemble a memory instruction (STR/LDR).
    Format: STR Xd, [Xn, Xm]  ->  opcode[7:6] | base[5:4] | offset[3:2] | data[1:0]
    
    STR X0, [X1, X2] means: Store X0 to memory at address (X1 + X2)
    LDR X0, [X1, X2] means: Load from memory at address (X1 + X2) into X0
    """
    instruction = (opcode << 6) | (base_reg << 4) | (offset_reg << 2) | data_reg
    return instruction


def assemble_instruction(line):
    """
    Parse and assemble a single instruction line.
    
    Supported formats:
      ADD Xd, Xn, Xm    - Add Xn + Xm, store in Xd
      SUB Xd, Xn, Xm    - Subtract Xn - Xm, store in Xd
      STR Xd, [Xn, Xm]  - Store Xd to memory at address Xn + Xm
      LDR Xd, [Xn, Xm]  - Load from memory at address Xn + Xm into Xd
    """
    # Clean up the line
    line = line.strip()
    if not line or line.startswith('#') or line.startswith('//'):
        return None
    
    # Split into tokens
    parts = line.replace(',', ' ').replace('[', ' ').replace(']', ' ').split()
    
    if len(parts) < 4:
        raise ValueError(f"Invalid instruction format: {line}")
    
    mnemonic = parts[0].upper()
    
    if mnemonic not in OPCODES:
        raise ValueError(f"Unknown instruction: {mnemonic}")
    
    opcode = OPCODES[mnemonic]
    
    if mnemonic in ('ADD', 'SUB'):
        # ALU instruction: ADD Xd, Xn, Xm
        dest = parse_register(parts[1])
        src1 = parse_register(parts[2])
        src2 = parse_register(parts[3])
        instruction = assemble_alu(opcode, dest, src1, src2)
        
        # Generate binary string for display
        binary = f"{opcode:02b} {dest:02b} {src1:02b} {src2:02b}"
        
    elif mnemonic in ('STR', 'LDR'):
        # Memory instruction: STR/LDR Xd, [Xn, Xm]
        data_reg = parse_register(parts[1])
        base_reg = parse_register(parts[2])
        offset_reg = parse_register(parts[3])
        instruction = assemble_mem(opcode, data_reg, base_reg, offset_reg)
        
        # Generate binary string for display
        binary = f"{opcode:02b} {base_reg:02b} {offset_reg:02b} {data_reg:02b}"
    
    return {
        'instruction': line,
        'binary': binary,
        'hex': f"0x{instruction:02X}",
        'decimal': instruction,
    }


def main():
    print("=" * 60)
    print("Simple CPU Assembler")
    print("=" * 60)
    print("\nInstruction Format:")
    print("  ADD Xd, Xn, Xm    - Add Xn + Xm, store in Xd")
    print("  SUB Xd, Xn, Xm    - Subtract Xn - Xm, store in Xd")
    print("  STR Xd, [Xn, Xm]  - Store Xd to memory[Xn + Xm]")
    print("  LDR Xd, [Xn, Xm]  - Load memory[Xn + Xm] into Xd")
    print("\nRegisters: X0, X1, X2, X3")
    print("=" * 60)
    
    # Example instructions
    examples = [
        "ADD X1, X0, X2",   # Add X0 + X2, store in X1
        "SUB X3, X1, X0",   # Subtract X1 - X0, store in X3
        "STR X0, [X1, X2]", # Store X0 to memory[X1 + X2]
        "LDR X3, [X0, X1]", # Load memory[X0 + X1] into X3
    ]
    
    print("\nExample Instructions:")
    print("-" * 60)
    print(f"{'Instruction':<20} {'Binary':<15} {'Hex':<8} {'Decimal':<8}")
    print("-" * 60)
    
    for example in examples:
        result = assemble_instruction(example)
        if result:
            print(f"{result['instruction']:<20} {result['binary']:<15} {result['hex']:<8} {result['decimal']:<8}")
    
    print("-" * 60)
    
    # Interactive mode
    print("\nEnter instructions (or 'quit' to exit):")
    while True:
        try:
            line = input("\n> ").strip()
            if line.lower() in ('quit', 'exit', 'q'):
                break
            if not line:
                continue
                
            result = assemble_instruction(line)
            if result:
                print(f"  Binary:  {result['binary']}")
                print(f"  Hex:     {result['hex']}")
                print(f"  Decimal: {result['decimal']}")
                
        except ValueError as e:
            print(f"  Error: {e}")
        except EOFError:
            break
    
    print("\nGoodbye!")


if __name__ == "__main__":
    main()