import Gen.IndexEn
import Gen.IndexFr
import Gen.Instruments007
set_option maxRecDepth 8192
set_option maxHeartbeats 0
namespace NorthwestTerritoriesLaw.Gen
theorem check_en_i0190 : danglingReferencesAt enEntryAt enRefs_i0190 = enExpectedDangling_i0190 := by decide
theorem check_fr_i0190 : danglingReferencesAt frEntryAt frRefs_i0190 = frExpectedDangling_i0190 := by decide
theorem check_en_i0191 : danglingReferencesAt enEntryAt enRefs_i0191 = enExpectedDangling_i0191 := by decide
theorem check_fr_i0191 : danglingReferencesAt frEntryAt frRefs_i0191 = frExpectedDangling_i0191 := by decide
end NorthwestTerritoriesLaw.Gen
