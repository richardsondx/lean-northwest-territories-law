import Gen.IndexEn
import Gen.IndexFr
import Gen.Instruments026
set_option maxRecDepth 8192
set_option maxHeartbeats 0
namespace NorthwestTerritoriesLaw.Gen
theorem check_en_i0662 : danglingReferencesAt enEntryAt enRefs_i0662 = enExpectedDangling_i0662 := by decide
theorem check_fr_i0662 : danglingReferencesAt frEntryAt frRefs_i0662 = frExpectedDangling_i0662 := by decide
theorem check_en_i0663 : danglingReferencesAt enEntryAt enRefs_i0663 = enExpectedDangling_i0663 := by decide
theorem check_fr_i0663 : danglingReferencesAt frEntryAt frRefs_i0663 = frExpectedDangling_i0663 := by decide
end NorthwestTerritoriesLaw.Gen
