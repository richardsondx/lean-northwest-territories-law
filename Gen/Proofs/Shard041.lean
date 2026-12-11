import Gen.IndexEn
import Gen.IndexFr
import Gen.Instruments017
set_option maxRecDepth 8192
set_option maxHeartbeats 0
namespace NorthwestTerritoriesLaw.Gen
theorem check_en_i0425 : danglingReferencesAt enEntryAt enRefs_i0425 = enExpectedDangling_i0425 := by decide
theorem check_fr_i0425 : danglingReferencesAt frEntryAt frRefs_i0425 = frExpectedDangling_i0425 := by decide
end NorthwestTerritoriesLaw.Gen
