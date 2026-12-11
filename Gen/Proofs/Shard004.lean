import Gen.IndexEn
import Gen.IndexFr
import Gen.Instruments002
set_option maxRecDepth 8192
set_option maxHeartbeats 0
namespace NorthwestTerritoriesLaw.Gen
theorem check_en_i0060 : danglingReferencesAt enEntryAt enRefs_i0060 = enExpectedDangling_i0060 := by decide
theorem check_fr_i0060 : danglingReferencesAt frEntryAt frRefs_i0060 = frExpectedDangling_i0060 := by decide
theorem check_en_i0061 : danglingReferencesAt enEntryAt enRefs_i0061 = enExpectedDangling_i0061 := by decide
theorem check_fr_i0061 : danglingReferencesAt frEntryAt frRefs_i0061 = frExpectedDangling_i0061 := by decide
end NorthwestTerritoriesLaw.Gen
