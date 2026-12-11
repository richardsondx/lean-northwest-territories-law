import Gen.IndexEn
import Gen.IndexFr
import Gen.Instruments013
set_option maxRecDepth 8192
set_option maxHeartbeats 0
namespace NorthwestTerritoriesLaw.Gen
theorem check_en_i0345 : danglingReferencesAt enEntryAt enRefs_i0345 = enExpectedDangling_i0345 := by decide
theorem check_fr_i0345 : danglingReferencesAt frEntryAt frRefs_i0345 = frExpectedDangling_i0345 := by decide
end NorthwestTerritoriesLaw.Gen
