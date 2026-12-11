import Gen.IndexEn
import Gen.IndexFr
import Gen.Instruments012
set_option maxRecDepth 8192
set_option maxHeartbeats 0
namespace NorthwestTerritoriesLaw.Gen
theorem check_en_i0322 : danglingReferencesAt enEntryAt enRefs_i0322 = enExpectedDangling_i0322 := by decide
theorem check_fr_i0322 : danglingReferencesAt frEntryAt frRefs_i0322 = frExpectedDangling_i0322 := by decide
theorem check_en_i0323 : danglingReferencesAt enEntryAt enRefs_i0323 = enExpectedDangling_i0323 := by decide
theorem check_fr_i0323 : danglingReferencesAt frEntryAt frRefs_i0323 = frExpectedDangling_i0323 := by decide
theorem check_en_i0324 : danglingReferencesAt enEntryAt enRefs_i0324 = enExpectedDangling_i0324 := by decide
end NorthwestTerritoriesLaw.Gen
