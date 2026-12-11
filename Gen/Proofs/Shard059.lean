import Gen.IndexEn
import Gen.IndexFr
import Gen.Instruments020
set_option maxRecDepth 8192
set_option maxHeartbeats 0
namespace NorthwestTerritoriesLaw.Gen
theorem check_en_i0512 : danglingReferencesAt enEntryAt enRefs_i0512 = enExpectedDangling_i0512 := by decide
theorem check_fr_i0512 : danglingReferencesAt frEntryAt frRefs_i0512 = frExpectedDangling_i0512 := by decide
theorem check_en_i0513 : danglingReferencesAt enEntryAt enRefs_i0513 = enExpectedDangling_i0513 := by decide
theorem check_fr_i0513 : danglingReferencesAt frEntryAt frRefs_i0513 = frExpectedDangling_i0513 := by decide
theorem check_en_i0514 : danglingReferencesAt enEntryAt enRefs_i0514 = enExpectedDangling_i0514 := by decide
theorem check_fr_i0514 : danglingReferencesAt frEntryAt frRefs_i0514 = frExpectedDangling_i0514 := by decide
end NorthwestTerritoriesLaw.Gen
