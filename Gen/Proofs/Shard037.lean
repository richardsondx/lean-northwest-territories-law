import Gen.IndexEn
import Gen.IndexFr
import Gen.Instruments014
set_option maxRecDepth 8192
set_option maxHeartbeats 0
namespace NorthwestTerritoriesLaw.Gen
theorem check_en_i0351 : danglingReferencesAt enEntryAt enRefs_i0351 = enExpectedDangling_i0351 := by decide
theorem check_fr_i0351 : danglingReferencesAt frEntryAt frRefs_i0351 = frExpectedDangling_i0351 := by decide
theorem check_en_i0352 : danglingReferencesAt enEntryAt enRefs_i0352 = enExpectedDangling_i0352 := by decide
theorem check_fr_i0352 : danglingReferencesAt frEntryAt frRefs_i0352 = frExpectedDangling_i0352 := by decide
end NorthwestTerritoriesLaw.Gen
