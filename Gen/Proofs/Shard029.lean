import Gen.IndexEn
import Gen.IndexFr
import Gen.Instruments012
set_option maxRecDepth 8192
set_option maxHeartbeats 0
namespace NorthwestTerritoriesLaw.Gen
theorem check_en_i0324 : danglingReferencesAt enEntryAt enRefs_i0324 = enExpectedDangling_i0324 := by decide
theorem check_fr_i0324 : danglingReferencesAt frEntryAt frRefs_i0324 = frExpectedDangling_i0324 := by decide
end NorthwestTerritoriesLaw.Gen
