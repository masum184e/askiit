# PostgreSQL ↔ Pydantic v2 ↔ TypeScript Type Mapping

| PostgreSQL (`database.sql`) | Pydantic v2 (`app/models/`) | TypeScript (`client/src/lib/types.ts`) | Notes |
| :--- | :--- | :--- | :--- |
| `SERIAL PRIMARY KEY` / `INT` | `int` | `number` | Required on `*Response`, omitted on `*Create` |
| `VARCHAR(N)` / `TEXT` | `str = Field(..., max_length=N)` | `string` | `str_strip_whitespace=True` trims automatically |
| `TEXT[]` / Junction Table | `list[str] = Field(default_factory=list)` | `string[]` | Normalize elements in `@field_validator` |
| `TIMESTAMPTZ` | `datetime` | `string` (ISO-8601) | Default to `datetime.now(timezone.utc)` |
| `DATE` | `date` | `string` (`YYYY-MM-DD`) | Use `datetime.date` |
| `ENUM` / `CHECK (col IN ...)` | `class MyEnum(str, Enum)` | Union literal (`"A" \| "B"`) | Inherit `(str, Enum)` for clean JSON serialization |
| Nullable column (`NULL`) | `T \| None = None` | `T \| null` | Always default optional fields to `None` |