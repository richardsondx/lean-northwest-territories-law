import Gen.IndexEn
import Gen.IndexFr
import Gen.Instruments027
set_option maxRecDepth 8192
set_option maxHeartbeats 0
namespace NorthwestTerritoriesLaw.Gen
theorem check_en_i0686 : danglingReferencesAt enEntryAt enRefs_i0686 = enExpectedDangling_i0686 := by decide
theorem check_fr_i0686 : danglingReferencesAt frEntryAt frRefs_i0686 = frExpectedDangling_i0686 := by decide
end NorthwestTerritoriesLaw.Gen
