import Gen.IndexEn
import Gen.IndexFr
import Gen.Instruments020
set_option maxRecDepth 8192
set_option maxHeartbeats 0
namespace NorthwestTerritoriesLaw.Gen
theorem check_en_i0509 : danglingReferencesAt enEntryAt enRefs_i0509 = enExpectedDangling_i0509 := by decide
theorem check_fr_i0509 : danglingReferencesAt frEntryAt frRefs_i0509 = frExpectedDangling_i0509 := by decide
theorem check_en_i0510 : danglingReferencesAt enEntryAt enRefs_i0510 = enExpectedDangling_i0510 := by decide
theorem check_fr_i0510 : danglingReferencesAt frEntryAt frRefs_i0510 = frExpectedDangling_i0510 := by decide
theorem check_en_i0511 : danglingReferencesAt enEntryAt enRefs_i0511 = enExpectedDangling_i0511 := by decide
theorem check_fr_i0511 : danglingReferencesAt frEntryAt frRefs_i0511 = frExpectedDangling_i0511 := by decide
end NorthwestTerritoriesLaw.Gen
