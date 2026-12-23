import pathlib
p = pathlib.Path("mapple/loader/shim/loader.c")
s = p.read_text()
old = "\t((xnu_entry_t)entry_pa)(ba_pa);\n"
assert old in s
new = r'''	uint64_t el;
	__asm__ volatile("mrs %0, CurrentEL" : "=r"(el));
	if ((el >> 2) == 2) {	/* drop to EL1h, MMU off, x0 = boot_args */
		register uint64_t x0 __asm__("x0") = ba_pa;
		__asm__ volatile(
			"mov x9, #(1 << 31)\n msr hcr_el2, x9\n"
			"ldr x9, =0x30d00800\n msr sctlr_el1, x9\n"
			"mrs x9, cnthctl_el2\n orr x9, x9, #3\n msr cnthctl_el2, x9\n"
			"msr cntvoff_el2, xzr\n"
			"mov x9, #0x33ff\n msr cptr_el2, x9\n"
			"msr hstr_el2, xzr\n"
			"mrs x9, midr_el1\n msr vpidr_el2, x9\n"
			"mrs x9, mpidr_el1\n msr vmpidr_el2, x9\n"
			"mrs x9, S3_4_C12_C9_5\n orr x9, x9, #0xf\n msr S3_4_C12_C9_5, x9\n isb\n"
			"mov x9, #0x3c5\n msr spsr_el2, x9\n"
			"msr elr_el2, %1\n"
			"isb\n eret\n"
			: : "r"(x0), "r"(entry_pa) : "x9", "memory");
	}
'''
p.write_text(s.replace(old, new + old, 1))
print("loader.c: EL2 -> EL1 before XNU")
