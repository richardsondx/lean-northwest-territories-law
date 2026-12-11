import Gen.IndexEn
import Gen.IndexFr
import Gen.Instruments007
set_option maxRecDepth 8192
set_option maxHeartbeats 0
namespace NorthwestTerritoriesLaw.Gen
theorem check_en_i0188 : danglingReferencesAt enEntryAt enRefs_i0188 = enExpectedDangling_i0188 := by decide
theorem check_fr_i0188 : danglingReferencesAt frEntryAt frRefs_i0188 = frExpectedDangling_i0188 := by decide
theorem check_en_i0189 : danglingReferencesAt enEntryAt enRefs_i0189 = enExpectedDangling_i0189 := by decide
theorem check_fr_i0189 : danglingReferencesAt frEntryAt frRefs_i0189 = frExpectedDangling_i0189 := by decide
end NorthwestTerritoriesLaw.Gen
