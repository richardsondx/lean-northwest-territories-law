import Gen.IndexEn
import Gen.IndexFr
import Gen.Instruments007
set_option maxRecDepth 8192
set_option maxHeartbeats 0
namespace NorthwestTerritoriesLaw.Gen
theorem check_en_i0194 : danglingReferencesAt enEntryAt enRefs_i0194 = enExpectedDangling_i0194 := by decide
theorem check_fr_i0194 : danglingReferencesAt frEntryAt frRefs_i0194 = frExpectedDangling_i0194 := by decide
end NorthwestTerritoriesLaw.Gen
