#!/usr/bin/env python3
"""Patch sleevel shadPS4 build: Win10 user-max cap (env-tunable) + career module fresh-load."""
import hashlib, struct, sys
from keystone import Ks, KS_ARCH_X86, KS_MODE_64

SRC = 'shadps4-full.exe'
DST = 'shadps4-patched.exe'
CAVE = 0x15f7096          # 362-byte int3 run at end of .text
CAVE_LEN = 362
WIN10_HOOK = 0x141854     # movabs rdx, 0x10000000000
LOAD_HOOK = 0x54fac4      # jae 0x54fb5e
GETENV_IAT = 0x35a69c8

def fo(rva):  # .text file offset
    return rva - 0xc00

data = bytearray(open(SRC, 'rb').read())
orig = bytes(data)
assert hashlib.sha256(orig).hexdigest() == \
    '06a17530e6238e74c97ac23a7c23a098d047a576f6bb93ddf2b7f26d983997d7', 'unexpected source exe'
assert data[fo(WIN10_HOOK):fo(WIN10_HOOK)+10] == bytes.fromhex('48ba0000000000010000')
assert data[fo(LOAD_HOOK):fo(LOAD_HOOK)+6] == bytes.fromhex('0f8394000000')
assert set(data[fo(CAVE):fo(CAVE)+CAVE_LEN]) == {0xcc}

ks = Ks(KS_ARCH_X86, KS_MODE_64)
def asm(code, addr):
    enc, _ = ks.asm(code, addr)
    return bytes(enc)

# --- Cave 1: Win10 cap. Entry: eax=sdk_version, rbp frame, rsp%16==0.
# SDK >= FW3.00 keeps 1 TiB; older SDK gets env SHADPS4_USER_MAX_TIB (1..84, default 8).
env_cave_addr = CAVE
env_asm = f'''
    push rcx
    push rdx
    push r8
    push r9
    push r10
    push r11
    cmp eax, 0x2ffffff
    ja keep_1tib
    lea rcx, [rip + env_name]
    sub rsp, 0x20
    call qword ptr [rip + {GETENV_IAT - (env_cave_addr + 0)}]
    add rsp, 0x20
    test rax, rax
    je default_cap
    xor ecx, ecx
    xor edx, edx
parse_loop:
    movzx r8d, byte ptr [rax + rdx]
    test r8b, r8b
    je parse_done
    sub r8d, 0x30
    cmp r8d, 9
    ja default_cap
    imul ecx, ecx, 10
    add ecx, r8d
    cmp ecx, 84
    ja default_cap
    inc rdx
    jmp parse_loop
parse_done:
    test rdx, rdx
    je default_cap
    test ecx, ecx
    je default_cap
    mov eax, ecx
    jmp compute
default_cap:
    mov eax, 8
compute:
    mov rax, rax
    shl rax, 40
    dec rax
    jmp store
keep_1tib:
    movabs rax, 0x10000000000
store:
    mov qword ptr [rbp + 0x290], rax
    pop r11
    pop r10
    pop r9
    pop r8
    pop rdx
    pop rcx
    jmp {0x14190c - env_cave_addr}
env_name:
'''
# keystone cannot resolve the getenv rip disp / jmp target as written; assemble with placeholders then fix.
# Simpler: build manually below.
env_code = b''
parts = []
def emit(code):
    global env_code
    env_code += asm(code, env_cave_addr + len(env_code))
def emit_raw(b):
    global env_code
    env_code += b

emit('push rcx; push rdx; push r8; push r9; push r10; push r11')
emit('cmp eax, 0x2ffffff')
ja_pos = len(env_code); emit_raw(b'\x0f\x87\x00\x00\x00\x00')          # placeholder rel8
lea_pos = len(env_code); emit_raw(b'\x48\x8d\x0d\x00\x00\x00\x00')  # lea rcx,[rip+disp32]
emit('sub rsp, 0x20')
call_pos = len(env_code); emit_raw(b'\xff\x15\x00\x00\x00\x00')     # call [rip+disp32]
emit('add rsp, 0x20')
emit('test rax, rax')
je1_pos = len(env_code); emit_raw(b'\x0f\x84\x00\x00\x00\x00')
emit('xor ecx, ecx; xor edx, edx')
parse_loop = len(env_code)
emit('movzx r8d, byte ptr [rax + rdx]')
emit('test r8b, r8b')
je2_pos = len(env_code); emit_raw(b'\x0f\x84\x00\x00\x00\x00')
emit('sub r8d, 0x30; cmp r8d, 9')
ja2_pos = len(env_code); emit_raw(b'\x0f\x87\x00\x00\x00\x00')
emit('imul ecx, ecx, 10; add ecx, r8d; cmp ecx, 84')
ja3_pos = len(env_code); emit_raw(b'\x0f\x87\x00\x00\x00\x00')
emit('inc rdx')
jmp_loop_pos = len(env_code); emit_raw(b'\xe9\x00\x00\x00\x00')
parse_done = len(env_code)
emit('test rdx, rdx')
je3_pos = len(env_code); emit_raw(b'\x0f\x84\x00\x00\x00\x00')
emit('test ecx, ecx')
je4_pos = len(env_code); emit_raw(b'\x0f\x84\x00\x00\x00\x00')
emit('mov eax, ecx')
jmp_compute_pos = len(env_code); emit_raw(b'\xe9\x00\x00\x00\x00')
default_cap = len(env_code)
emit('mov eax, 8')
compute = len(env_code)
emit('mov eax, eax; shl rax, 40; dec rax')
jmp_store_pos = len(env_code); emit_raw(b'\xe9\x00\x00\x00\x00')
keep_1tib = len(env_code)
emit('movabs rax, 0x10000000000')
store = len(env_code)
emit('mov qword ptr [rbp + 0x290], rax')
emit('pop r11; pop r10; pop r9; pop r8; pop rdx; pop rcx')
jmp_out_pos = len(env_code); emit_raw(b'\xe9\x00\x00\x00\x00')
env_name_pos = len(env_code)
emit_raw(b'SHADPS4_USER_MAX_TIB\x00')

env_code = bytearray(env_code)
def fix8(pos, target):
    if env_code[pos] == 0xe9:
        struct.pack_into('<i', env_code, pos+1, target - (pos+5))
    else:
        struct.pack_into('<i', env_code, pos+2, target - (pos+6))
fix8(ja_pos, keep_1tib); fix8(je1_pos, default_cap); fix8(je2_pos, parse_done)
fix8(ja2_pos, default_cap); fix8(ja3_pos, default_cap); fix8(jmp_loop_pos, parse_loop)
fix8(je3_pos, default_cap); fix8(je4_pos, default_cap)
fix8(jmp_compute_pos, compute); fix8(jmp_store_pos, store)
struct.pack_into('<i', env_code, lea_pos+3, env_name_pos - (lea_pos+7))
struct.pack_into('<i', env_code, call_pos+2, GETENV_IAT - (env_cave_addr + call_pos + 6))
struct.pack_into('<i', env_code, jmp_out_pos+1, 0x14190c - (env_cave_addr + jmp_out_pos + 5))

# --- Cave 2: career fresh-load. Entry: esi = module index, r14 = Linker.
# Sleevel Module layout (ctor 0x562bf0, Start 0x565dd0): +0x8 is a
# std::filesystem::path (wide string: ptr +0x8, size +0x18, cap +0x20,
# SSO cap 7) holding the HOST path; +0x28 is the narrow std::string module
# name (ptr +0x28, size +0x38, cap +0x40) = path.filename() converted to
# narrow, e.g. "FootballCompEngzf.prx" (21). v2 checked the wide path size
# ==21, v3 checked wide path size==71 + narrow bytes at offset 50; both
# never fired (wide chars are UTF-16LE, host path length unknown).
# v4 checks the narrow name: size +0x38==21, "FootballComp" at offset 0.
load_cave_addr = CAVE + len(env_code)
lc = b''
def emit2(code):
    global lc
    lc += asm(code, load_cave_addr + len(lc))
def emit2_raw(b):
    global lc
    lc += b
emit2('test esi, esi')
js_pos = len(lc); emit2_raw(b'\x0f\x88\x00\x00\x00\x00')               # negative -> fresh (original fallthrough)
emit2('mov rax, qword ptr [r14 + 0xc8]')
emit2('mov rax, qword ptr [rax + rsi*8]')  # vec[index]
emit2('test rax, rax')
je_pos = len(lc); emit2_raw(b'\x0f\x84\x00\x00\x00\x00')
emit2('cmp qword ptr [rax + 0x38], 21')    # narrow name length
jne_pos = len(lc); emit2_raw(b'\x0f\x85\x00\x00\x00\x00')
emit2('push rcx')
emit2('mov rcx, qword ptr [rax + 0x28]')   # size 21 > SSO 15, always heap ptr
have_ptr = len(lc)
emit2('movabs rax, 0x6c6c6162746f6f46')      # "Football"
emit2('cmp qword ptr [rcx], rax')
jne2_pos = len(lc); emit2_raw(b'\x0f\x85\x00\x00\x00\x00')
emit2('cmp dword ptr [rcx + 8], 0x7a676e45') # placeholder, fixed to "Comp" below
jne3_pos = len(lc); emit2_raw(b'\x0f\x85\x00\x00\x00\x00')
emit2('pop rcx')
jmp_fresh_pos = len(lc); emit2_raw(b'\xe9\x00\x00\x00\x00')
found_pop = len(lc)
emit2('pop rcx')
found = len(lc)
jmp_found_pos = len(lc); emit2_raw(b'\xe9\x00\x00\x00\x00')
fresh = len(lc)
jmp_fresh2_pos = len(lc); emit2_raw(b'\xe9\x00\x00\x00\x00')

lc = bytearray(lc)
def fix8b(pos, target):
    if lc[pos] == 0xe9:
        struct.pack_into('<i', lc, pos+1, target - (pos+5))
    else:
        struct.pack_into('<i', lc, pos+2, target - (pos+6))
fix8b(js_pos, fresh); fix8b(je_pos, found); fix8b(jne_pos, found)
fix8b(jne2_pos, found_pop); fix8b(jne3_pos, found_pop)
struct.pack_into('<i', lc, jmp_fresh_pos+1, 0x54faca - (load_cave_addr + jmp_fresh_pos + 5))
struct.pack_into('<i', lc, jmp_found_pos+1, 0x54fb5e - (load_cave_addr + jmp_found_pos + 5))
struct.pack_into('<i', lc, jmp_fresh2_pos+1, 0x54faca - (load_cave_addr + jmp_fresh2_pos + 5))

# NOTE: name check uses "Football" at name+0 + dword at +8 = "Comp".
# Fix the dword constant: little-endian "Comp" = 0x706d6f43. Patch the imm32 in lc.
idx = bytes(lc).find(struct.pack('<I', 0x7a676e45))
assert idx > 0
struct.pack_into('<I', lc, idx, 0x706d6f43)

total = len(env_code) + len(lc)
print(f'env cave {len(env_code)}B @ {env_cave_addr:#x}, load cave {len(lc)}B @ {load_cave_addr:#x}, total {total}/{CAVE_LEN}')
assert total <= CAVE_LEN

data[fo(CAVE):fo(CAVE)+len(env_code)] = env_code
data[fo(load_cave_addr):fo(load_cave_addr)+len(lc)] = lc
# hooks
data[fo(WIN10_HOOK):fo(WIN10_HOOK)+10] = b'\xe9' + struct.pack('<i', env_cave_addr - (WIN10_HOOK+5)) + b'\x90'*5
data[fo(LOAD_HOOK):fo(LOAD_HOOK)+6] = b'\xe9' + struct.pack('<i', load_cave_addr - (LOAD_HOOK+5)) + b'\x90'

open(DST, 'wb').write(data)
diff = [i for i in range(len(data)) if data[i] != orig[i]]
print(f'changed bytes: {len(diff)}, ranges: hook1 {WIN10_HOOK:#x}, hook2 {LOAD_HOOK:#x}, cave {CAVE:#x}..{CAVE+total:#x}')
print('patched sha256', hashlib.sha256(bytes(data)).hexdigest())
print('size', len(data))
