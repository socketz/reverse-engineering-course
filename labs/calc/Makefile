CC = gcc
CFLAGS = -O0 -g -no-pie -fno-pie -Wall

all: calc calc_strip libmate.so pinvoke.exe rust_demo go_demo JavaDemo.class cil_demo.exe c_opt c_opt_o2 c_opt_os cpp_demo cpp_demo_o2 arm_asm arm32 arm32_thumb arm32_o2 calc_arm arm_args arm_flags arm_flags_o2 arm_mem arm_mem_o2 arm_frame arm_frame_canary arm_abi probe calc_long insn control args frame patterns ejercicios maps stack stack_canary heap heap_overflow proc exec zombie threads vmem raw int80 ptrace_detect boundary hook.so hook_write.so obs calc_pie calc_execstack calc_canary calc_fort calc_pie calc_execstack calc_canary calc_fort

calc: calc.c
	$(CC) $(CFLAGS) calc.c -o calc

probe: probe.c suma.S
	$(CC) $(CFLAGS) probe.c suma.S -o probe

calc_long: calc_long.c
	$(CC) $(CFLAGS) calc_long.c -o calc_long

insn: insn.c
	$(CC) $(CFLAGS) insn.c -o insn

control: control.c
	$(CC) $(CFLAGS) control.c -o control

args: args.c
	$(CC) $(CFLAGS) args.c -o args

frame: frame.c
	$(CC) $(CFLAGS) frame.c -o frame

patterns: patterns.c
	$(CC) $(CFLAGS) patterns.c -o patterns

conv32: conv.c
	$(CC) -m32 $(CFLAGS) conv.c -o conv32

conv_win.exe: conv_win.c
	i686-w64-mingw32-gcc $(CFLAGS) conv_win.c -o conv_win.exe

conv_this.exe: conv_thiscall.cpp
	i686-w64-mingw32-g++ $(CFLAGS) conv_thiscall.cpp -o conv_this.exe

ejercicios: ejercicios.c
	$(CC) $(CFLAGS) ejercicios.c -o ejercicios

maps: maps.c
	$(CC) $(CFLAGS) maps.c -o maps

stack: stack.c
	$(CC) $(CFLAGS) -fno-stack-protector stack.c -o stack

stack_canary: stack.c
	$(CC) $(CFLAGS) -fstack-protector-strong stack.c -o stack_canary

heap: heap.c
	$(CC) $(CFLAGS) heap.c -o heap

heap_overflow: heap_overflow.c
	$(CC) $(CFLAGS) heap_overflow.c -o heap_overflow

proc: proc.c
	$(CC) $(CFLAGS) proc.c -o proc

exec: exec.c
	$(CC) $(CFLAGS) exec.c -o exec

zombie: zombie.c
	$(CC) $(CFLAGS) zombie.c -o zombie

threads: threads.c
	$(CC) $(CFLAGS) -pthread threads.c -o threads

threads_tsan: threads.c
	$(CC) $(CFLAGS) -pthread -fsanitize=thread threads.c -o threads_tsan

vmem: vmem.c
	$(CC) $(CFLAGS) vmem.c -o vmem

raw: raw.c
	$(CC) $(CFLAGS) raw.c -o raw

int80: int80.c
	$(CC) $(CFLAGS) int80.c -o int80

ptrace_detect: ptrace_detect.c
	$(CC) $(CFLAGS) ptrace_detect.c -o ptrace_detect

boundary: boundary.c
	$(CC) $(CFLAGS) boundary.c -o boundary

hook.so: hook.c
	$(CC) -shared -fPIC -O0 -g -Wall hook.c -o hook.so -ldl

hook_write.so: hook_write.c
	$(CC) -shared -fPIC -O0 -g -Wall hook_write.c -o hook_write.so -ldl

obs: obs.c
	$(CC) $(CFLAGS) obs.c -o obs

calc_pie: calc.c
	$(CC) $(CFLAGS) -fPIE -pie calc.c -o calc_pie

calc_execstack: calc.c
	$(CC) $(CFLAGS) -z execstack calc.c -o calc_execstack

calc_canary: calc.c
	$(CC) $(CFLAGS) -fstack-protector-all calc.c -o calc_canary

calc_fort: calc.c
	$(CC) -O2 -g -D_FORTIFY_SOURCE=2 -fstack-protector-strong -fPIE -pie calc.c -o calc_fort

calc_arm: calc.c
	aarch64-linux-gnu-gcc -O0 -g -no-pie calc.c -o calc_arm -static

arm_args: arm_args.c
	aarch64-linux-gnu-gcc -O0 -g -Wall arm_args.c -o arm_args -static

arm_flags: arm_flags.c
	aarch64-linux-gnu-gcc -O0 -g -Wall arm_flags.c -o arm_flags -static

arm_flags_o2: arm_flags.c
	aarch64-linux-gnu-gcc -O2 -g -Wall arm_flags.c -o arm_flags_o2 -static

arm_mem: arm_mem.c
	aarch64-linux-gnu-gcc -O0 -g -Wall arm_mem.c -o arm_mem -static

arm_mem_o2: arm_mem.c
	aarch64-linux-gnu-gcc -O2 -g -Wall arm_mem.c -o arm_mem_o2 -static

arm_frame: arm_frame.c
	aarch64-linux-gnu-gcc -O0 -g -Wall arm_frame.c -o arm_frame -static

arm_frame_canary: arm_frame.c
	aarch64-linux-gnu-gcc -O0 -g -fstack-protector-all -Wall arm_frame.c -o arm_frame_canary -static

arm_abi: arm_abi.c
	aarch64-linux-gnu-gcc -O0 -g -Wall arm_abi.c -o arm_abi -static

arm32: arm32.c
	arm-linux-gnueabihf-gcc -O0 -g -Wall -marm arm32.c -o arm32 -static

arm32_thumb: arm32.c
	arm-linux-gnueabihf-gcc -O0 -g -Wall -mthumb arm32.c -o arm32_thumb -static

arm32_o2: arm32.c
	arm-linux-gnueabihf-gcc -O2 -g -Wall -marm arm32.c -o arm32_o2 -static

arm_asm: arm_asm.c arm_asm.S
	aarch64-linux-gnu-gcc -O0 -g -no-pie arm_asm.c arm_asm.S -o arm_asm -static

cpp_demo: cpp_demo.cpp
	$(CXX) -O0 -g -no-pie -fno-pie -Wall cpp_demo.cpp -o cpp_demo

cpp_demo_o2: cpp_demo.cpp
	$(CXX) -O2 -g -no-pie -fno-pie -Wall cpp_demo.cpp -o cpp_demo_o2

c_opt: c_opt.c
	$(CC) -O0 -g -no-pie -fno-pie -Wall c_opt.c -o c_opt

c_opt_o2: c_opt.c
	$(CC) -O2 -g -no-pie -fno-pie -Wall c_opt.c -o c_opt_o2

c_opt_os: c_opt.c
	$(CC) -Os -g -no-pie -fno-pie -Wall c_opt.c -o c_opt_os

cil_demo.exe: cil_demo.cs
	mcs -out:cil_demo.exe cil_demo.cs

JavaDemo.class: JavaDemo.java
	javac -g JavaDemo.java

rust_demo: rust_demo.rs
	rustc -g rust_demo.rs -o rust_demo

go_demo: go_demo.go
	GOCACHE=/tmp/gocache go build -o go_demo go_demo.go

libmate.so: mate.c
	$(CC) -O0 -g -fPIC -shared mate.c -o libmate.so

pinvoke.exe: pinvoke.cs
	mcs -out:pinvoke.exe pinvoke.cs

calc_strip: calc
	cp calc calc_strip && strip --strip-all calc_strip

clean:
	rm -f calc calc_strip libmate.so pinvoke.exe rust_demo go_demo JavaDemo.class Animal.class Perro.class cil_demo.exe c_opt c_opt_o2 c_opt_os cpp_demo cpp_demo_o2 arm_asm arm32 arm32_thumb arm32_o2 calc_arm calc_arm_dyn arm_args arm_flags arm_flags_o2 arm_mem arm_mem_o2 arm_frame arm_frame_canary arm_abi probe calc_long insn control control_o2 args args_o2 frame patterns patterns_o2 ejercicios maps maps_pie stack stack_canary heap heap_overflow proc exec zombie threads threads_tsan vmem raw int80 ptrace_detect boundary hook.so hook_write.so obs calc_pie calc_execstack calc_canary calc_fort calc_pie calc_execstack calc_canary calc_fort obs hook.so hook_write.so obs calc_pie calc_execstack calc_canary calc_fort calc_pie calc_execstack calc_canary calc_fort conv32 conv_win.exe conv_this.exe
