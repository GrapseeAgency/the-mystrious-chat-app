"""Computation-only pre-geometry acceleration for the exact local conforming
V572 full strict source audit. It still regenerates every exact source
coordinate and validates the source plan SHA for every key before running
all unchanged true original wood diagonal, explicit skin and pair predicates.
No source visibility/predicate/cap/memory relaxation or native launch."""
from pathlib import Path
import ginkgo_v572_conforming_local_host_diagonal_ribbons_source as source
import audit_ginkgo_v572_local_host_diagonal_conforming_ribbon_interiors_source as audit
import accelerate_ginkgo_v572_exact_local_support_host_cache as accel
if __name__=='__main__':
 source.need(source.sha(Path(source.__file__))=='027781bb64105043f069ac77a7c630488b19254fee75c765d89699239f7b0b38' and source.sha(Path(audit.__file__))=='9d842b67c46810cdf15cb4bb3dab7a4f55aa0d041fe1579ccc47941229c42c03' and source.sha(Path(accel.__file__))=='5f11abb350fa28d6ba91d8461638211f0c72365dc8316b1e56e3652b3629857e','actual exact source point/strict/compute-only cache modules')
 source.support=accel.accelerated;audit.main()
