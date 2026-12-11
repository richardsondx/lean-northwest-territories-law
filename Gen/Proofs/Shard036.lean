import Gen.IndexEn
import Gen.IndexFr
import Gen.Instruments014
set_option maxRecDepth 8192
set_option maxHeartbeats 0
namespace NorthwestTerritoriesLaw.Gen
theorem check_en_i0359 : danglingReferencesAt enEntryAt enRefs_i0359 = enExpectedDangling_i0359 := by decide
theorem check_fr_i0359 : danglingReferencesAt frEntryAt frRefs_i0359 = frExpectedDangling_i0359 := by decide
end NorthwestTerritoriesLaw.Gen
