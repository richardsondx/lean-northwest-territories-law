import Gen.IndexEn
import Gen.IndexFr
import Gen.Instruments003
set_option maxRecDepth 8192
set_option maxHeartbeats 0
namespace NorthwestTerritoriesLaw.Gen
theorem check_en_i0081 : danglingReferencesAt enEntryAt enRefs_i0081 = enExpectedDangling_i0081 := by decide
end NorthwestTerritoriesLaw.Gen
