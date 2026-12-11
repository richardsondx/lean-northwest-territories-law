import Gen.IndexEn
import Gen.IndexFr
import Gen.Instruments021
set_option maxRecDepth 8192
set_option maxHeartbeats 0
namespace NorthwestTerritoriesLaw.Gen
theorem check_en_i0543 : danglingReferencesAt enEntryAt enRefs_i0543 = enExpectedDangling_i0543 := by decide
theorem check_fr_i0543 : danglingReferencesAt frEntryAt frRefs_i0543 = frExpectedDangling_i0543 := by decide
end NorthwestTerritoriesLaw.Gen
