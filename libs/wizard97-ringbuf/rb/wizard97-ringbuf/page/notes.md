<!-- vl-note 000040 N4 -->
- **[N4]** Without user-supplied `RB_ATOMIC_START/END` macros wizard97 is not
  ISR-safe, as its own header warns. With them: 0 errors (wizard97 + PRIMASK
  macros).
