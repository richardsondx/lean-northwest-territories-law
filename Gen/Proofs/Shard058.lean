import Gen.IndexEn
import Gen.IndexFr
import Gen.Instruments020
set_option maxRecDepth 8192
set_option maxHeartbeats 0
namespace NorthwestTerritoriesLaw.Gen
theorem check_en_i0515 : danglingReferencesAt enEntryAt enRefs_i0515 = enExpectedDangling_i0515 := by decide
theorem check_fr_i0515 : danglingReferencesAt frEntryAt frRefs_i0515 = frExpectedDangling_i0515 := by decide
theorem check_en_i0516 : danglingReferencesAt enEntryAt enRefs_i0516 = enExpectedDangling_i0516 := by decide
theorem check_fr_i0516 : danglingReferencesAt frEntryAt frRefs_i0516 = frExpectedDangling_i0516 := by decide
end NorthwestTerritoriesLaw.Gen
