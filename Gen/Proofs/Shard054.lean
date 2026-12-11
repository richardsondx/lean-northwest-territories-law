import Gen.IndexEn
import Gen.IndexFr
import Gen.Instruments020
set_option maxRecDepth 8192
set_option maxHeartbeats 0
namespace NorthwestTerritoriesLaw.Gen
theorem check_en_i0505 : danglingReferencesAt enEntryAt enRefs_i0505 = enExpectedDangling_i0505 := by decide
theorem check_fr_i0505 : danglingReferencesAt frEntryAt frRefs_i0505 = frExpectedDangling_i0505 := by decide
theorem check_en_i0506 : danglingReferencesAt enEntryAt enRefs_i0506 = enExpectedDangling_i0506 := by decide
theorem check_fr_i0506 : danglingReferencesAt frEntryAt frRefs_i0506 = frExpectedDangling_i0506 := by decide
end NorthwestTerritoriesLaw.Gen
