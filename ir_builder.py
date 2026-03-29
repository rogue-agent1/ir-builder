#!/usr/bin/env python3
"""Intermediate representation builder (SSA-like). Zero dependencies."""
import sys

class Value:
    def __init__(self, name, type="i32"):
        self.name = name; self.type = type
    def __repr__(self): return f"%{self.name}"

class Instruction:
    def __init__(self, op, result=None, *operands, **attrs):
        self.op = op; self.result = result; self.operands = list(operands); self.attrs = attrs
    def __repr__(self):
        ops = ", ".join(str(o) for o in self.operands)
        r = f"%{self.result.name} = " if self.result else ""
        return f"  {r}{self.op} {ops}"

class Block:
    def __init__(self, label):
        self.label = label; self.instructions = []; self.terminated = False
    def __repr__(self):
        instrs = "\n".join(str(i) for i in self.instructions)
        return f"{self.label}:\n{instrs}"

class Function:
    def __init__(self, name, params=None, ret_type="i32"):
        self.name = name; self.params = params or []; self.ret_type = ret_type
        self.blocks = []; self._counter = 0
    def new_value(self, prefix="v"):
        self._counter += 1
        return Value(f"{prefix}{self._counter}")
    def add_block(self, label):
        b = Block(label); self.blocks.append(b); return b
    def __repr__(self):
        params = ", ".join(f"{p.type} %{p.name}" for p in self.params)
        blocks = "\n".join(str(b) for b in self.blocks)
        return f"define {self.ret_type} @{self.name}({params}) {{\n{blocks}\n}}"

class IRBuilder:
    def __init__(self, func):
        self.func = func; self.block = None
    def set_block(self, block): self.block = block
    def _emit(self, instr):
        if self.block: self.block.instructions.append(instr)
        return instr.result

    def add(self, a, b):
        r = self.func.new_value(); return self._emit(Instruction("add", r, a, b))
    def sub(self, a, b):
        r = self.func.new_value(); return self._emit(Instruction("sub", r, a, b))
    def mul(self, a, b):
        r = self.func.new_value(); return self._emit(Instruction("mul", r, a, b))
    def div(self, a, b):
        r = self.func.new_value(); return self._emit(Instruction("div", r, a, b))
    def cmp(self, op, a, b):
        r = self.func.new_value(); return self._emit(Instruction(f"cmp {op}", r, a, b))
    def load(self, ptr):
        r = self.func.new_value(); return self._emit(Instruction("load", r, ptr))
    def store(self, val, ptr):
        return self._emit(Instruction("store", None, val, ptr))
    def alloca(self, type="i32"):
        r = self.func.new_value("ptr"); return self._emit(Instruction("alloca", r, type))
    def br(self, label):
        self._emit(Instruction("br", None, label)); self.block.terminated = True
    def cond_br(self, cond, true_label, false_label):
        self._emit(Instruction("br", None, cond, true_label, false_label)); self.block.terminated = True
    def ret(self, val=None):
        self._emit(Instruction("ret", None, val) if val else Instruction("ret void")); self.block.terminated = True
    def call(self, func_name, *args):
        r = self.func.new_value(); return self._emit(Instruction(f"call @{func_name}", r, *args))
    def phi(self, *pairs):
        r = self.func.new_value(); return self._emit(Instruction("phi", r, *[f"[{v}, {l}]" for v,l in pairs]))
    def const(self, value):
        return Value(str(value))

if __name__ == "__main__":
    fn = Function("add", [Value("a"), Value("b")])
    entry = fn.add_block("entry")
    b = IRBuilder(fn)
    b.set_block(entry)
    result = b.add(fn.params[0], fn.params[1])
    b.ret(result)
    print(fn)
