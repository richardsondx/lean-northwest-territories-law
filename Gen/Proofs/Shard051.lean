import Gen.IndexEn
import Gen.IndexFr
import Gen.Instruments018
set_option maxRecDepth 8192
set_option maxHeartbeats 0
namespace NorthwestTerritoriesLaw.Gen
theorem check_en_i0469 : danglingReferencesAt enEntryAt enRefs_i0469 = enExpectedDangling_i0469 := by decide
theorem check_fr_i0469 : danglingReferencesAt frEntryAt frRefs_i0469 = frExpectedDangling_i0469 := by decide
end NorthwestTerritoriesLaw.Gen
