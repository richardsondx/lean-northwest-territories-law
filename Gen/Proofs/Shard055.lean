import Gen.IndexEn
import Gen.IndexFr
import Gen.Instruments020
set_option maxRecDepth 8192
set_option maxHeartbeats 0
namespace NorthwestTerritoriesLaw.Gen
theorem check_en_i0507 : danglingReferencesAt enEntryAt enRefs_i0507 = enExpectedDangling_i0507 := by decide
theorem check_fr_i0507 : danglingReferencesAt frEntryAt frRefs_i0507 = frExpectedDangling_i0507 := by decide
theorem check_en_i0508 : danglingReferencesAt enEntryAt enRefs_i0508 = enExpectedDangling_i0508 := by decide
theorem check_fr_i0508 : danglingReferencesAt frEntryAt frRefs_i0508 = frExpectedDangling_i0508 := by decide
end NorthwestTerritoriesLaw.Gen
