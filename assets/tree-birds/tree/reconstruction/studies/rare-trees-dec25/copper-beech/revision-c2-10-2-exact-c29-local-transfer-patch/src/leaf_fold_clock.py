"""Relative basis=open and alt=folded. Shared source donor clocks, not per-point age simulation."""
def leaf_fold_keys(bee,g,kind):
 if kind.startswith('nursery'):
  # Source has thousands of attached previous young leaf stations through
  # f245 and major release after f261. Preserve old fully curled f278 onward
  # (in particular the original f282 rooted/litter camera shape).
  return ((1,1.),(12,.72),(30,.08),(48,0.),(248,0.),(260,.56),(267,.88),(278,1.))
 if bee:
  # Actual prior group median emergence f355.4-355.7, median fullness
  # f376.5-376.7 and upper quartile f381.8/381.9; first tiny tissue folded.
  return ((1,1.),(327+g,1.),(343+g,.78),(364+g,.25),(384+g,0.),(540,0.),(574,.08),(593,.24),(615,.48),(644,.65))
 # Exact current C3.4/5 adult Redbud group median first dates
 # f390.9/402.2/411.4/415.5, local early minority begins f373.
 # Their 75th-percentile full dates are f424.4/431.4/437.2/440.8.
 start=(389,400,408,413)[g];full=(424,431,437,441)[g]
 return ((1,1.),(370,1.),(382,.76),(start+8,.26),(full,0.),(548,0.),(584,.12),(615,.48),(644,.65))
