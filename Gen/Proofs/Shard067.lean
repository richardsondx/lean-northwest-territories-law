import Gen.IndexEn
import Gen.IndexFr
import Gen.Instruments023
set_option maxRecDepth 8192
set_option maxHeartbeats 0
namespace NorthwestTerritoriesLaw.Gen
theorem check_en_i0576 : danglingReferencesAt enEntryAt enRefs_i0576 = enExpectedDangling_i0576 := by decide
theorem check_fr_i0576 : danglingReferencesAt frEntryAt frRefs_i0576 = frExpectedDangling_i0576 := by decide
end NorthwestTerritoriesLaw.Gen
