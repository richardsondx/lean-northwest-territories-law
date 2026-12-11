import Gen.IndexEn
import Gen.IndexFr
import Gen.Instruments002
set_option maxRecDepth 8192
set_option maxHeartbeats 0
namespace NorthwestTerritoriesLaw.Gen
theorem check_en_i0062 : danglingReferencesAt enEntryAt enRefs_i0062 = enExpectedDangling_i0062 := by decide
theorem check_fr_i0062 : danglingReferencesAt frEntryAt frRefs_i0062 = frExpectedDangling_i0062 := by decide
end NorthwestTerritoriesLaw.Gen
