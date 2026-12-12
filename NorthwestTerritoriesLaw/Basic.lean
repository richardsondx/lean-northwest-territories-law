/-!
Core data and checkers for the Northwest Territories legislation corpus.
This module contains no generated data and uses Lean core only.
-/
namespace NorthwestTerritoriesLaw

inductive Language where
  | english
  | french
  deriving DecidableEq, Repr

inductive InstrumentKind where
  | act
  | regulation
  deriving DecidableEq, Repr

/-- A designation is identified by its complete part/schedule context and label. -/
structure SectionIdentity where
  context : String
  label : String
  deriving DecidableEq, Repr

/-- Structural form markers retained from the printed instrument. -/
structure Subdivision where
  kind : String
  label : String
  deriving DecidableEq, Repr

structure Section where
  identity : SectionIdentity
  subdivisions : Array Subdivision
  deriving DecidableEq, Repr

inductive ReferenceKind where
  | internal
  | external
  | definition
  deriving DecidableEq, Repr

inductive ReferenceBlock where
  | operative
  | relatedProvisions
  | amendmentsNotInForce
  | historicalNote
  | table
  deriving DecidableEq, Repr

/--
A reference stores the list position that it claims resolves the target.
For an internal reference, `targetInstrumentPos` is the current instrument's
position in the language-specific directory. `targetSectionPos` is the
section's position within that instrument. External references use the same
two positions in the corpus directory. The proof checks the positions against
the generated directory; the PDF parser does not itself establish resolution.
-/
structure Reference where
  /-- `none` denotes a reference printed in a table heading rather than in a section. -/
  sourceSectionPos : Option Nat
  sourceContext : String
  sourceLabel : String
  targetInstrument : String
  targetInstrumentPos : Nat
  targetPartPos : Option Nat
  targetSectionContext : String
  targetSection : String
  targetSectionPos : Nat
  kind : ReferenceKind
  block : ReferenceBlock
  deriving DecidableEq, Repr

structure Instrument where
  id : String
  title : String
  language : Language
  kind : InstrumentKind
  sections : Array Section
  references : Array Reference
  expectedDangling : Array Reference
  deriving DecidableEq, Repr

structure InstrumentIndexEntry where
  id : String
  parts : Array SectionIdentity
  sections : Array Section
  deriving DecidableEq, Repr

def sectionAt (entry : InstrumentIndexEntry) (pos : Nat) : Option Section :=
  entry.sections[pos]?

def resolvesAt (entryAt : Nat → Option InstrumentIndexEntry) (r : Reference) : Bool :=
  match entryAt r.targetInstrumentPos with
  | none => false
  | some entry =>
      entry.id == r.targetInstrument &&
      match r.targetPartPos with
      | some pos =>
          match entry.parts[pos]? with
          | none => false
          | some part => part.context == r.targetSectionContext && part.label == r.targetSection
      | none =>
          match sectionAt entry r.targetSectionPos with
          | none => false
          | some sec => sec.identity.context == r.targetSectionContext &&
              sec.identity.label == r.targetSection

def resolves (directory : Array InstrumentIndexEntry) (r : Reference) : Bool :=
  resolvesAt (fun pos => directory[pos]?) r

def danglingReferencesAt (entryAt : Nat → Option InstrumentIndexEntry)
    (refs : Array Reference) : Array Reference :=
  refs.filter fun r => !(resolvesAt entryAt r)

def danglingReferences (directory : Array InstrumentIndexEntry)
    (refs : Array Reference) : Array Reference :=
  danglingReferencesAt (fun pos => directory[pos]?) refs

/-- The dangling-reference check distributes over array append. This
lets a large instrument's proof be checked in chunks: each chunk is a
separate `decide` over a slice of the references, and this lemma joins
the chunk results into the whole-instrument result. -/
theorem danglingReferencesAt_append (entryAt : Nat → Option InstrumentIndexEntry)
    (xs ys : Array Reference) :
    danglingReferencesAt entryAt (xs ++ ys) =
      danglingReferencesAt entryAt xs ++ danglingReferencesAt entryAt ys :=
  Array.filter_append (by simp [Array.size_append])

def duplicateDesignations (sections : Array Section) : Array SectionIdentity :=
  ((List.range sections.size).filterMap fun i =>
    match sections[i]? with
    | none => none
    | some sec =>
        if (sections.extract 0 i).any (fun earlier => earlier.identity == sec.identity)
        then some sec.identity else none).toArray

def identities (sections : Array Section) : Array SectionIdentity :=
  sections.map Section.identity

def structuralDifference (en fr : Array Section) : Bool :=
  identities en != identities fr

end NorthwestTerritoriesLaw
