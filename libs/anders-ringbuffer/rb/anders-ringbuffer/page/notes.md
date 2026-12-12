<!-- vl-note 000020 N2 -->
- **[N2]** AndersKaloer makes no statement on concurrency (its README and
  header only ask for a power-of-two size), so its results are observed, not
  verdicts. It uses plain variables; this build happens to keep a safe store
  order, which the language does not guarantee. Its queue function overwrites
  when full; the adapter checks for space first.
