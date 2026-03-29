from ir_builder import Function, IRBuilder, Value
fn = Function("test", [Value("a"), Value("b")])
entry = fn.add_block("entry")
b = IRBuilder(fn)
b.set_block(entry)
r = b.add(fn.params[0], fn.params[1])
assert r is not None
b.ret(r)
s = str(fn)
assert "add" in s and "ret" in s
print("IR builder tests passed")