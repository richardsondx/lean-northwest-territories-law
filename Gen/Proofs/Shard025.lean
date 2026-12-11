import Gen.IndexEn
import Gen.IndexFr
import Gen.Instruments009
set_option maxRecDepth 8192
set_option maxHeartbeats 0
namespace NorthwestTerritoriesLaw.Gen
theorem check_en_i0235 : danglingReferencesAt enEntryAt enRefs_i0235 = enExpectedDangling_i0235 := by decide
theorem check_fr_i0235 : danglingReferencesAt frEntryAt frRefs_i0235 = frExpectedDangling_i0235 := by decide
end NorthwestTerritoriesLaw.Gen
