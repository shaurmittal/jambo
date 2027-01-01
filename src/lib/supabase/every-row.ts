/** The most rows Supabase sends in one answer (`max_rows` in its config). */
const ROWS_PER_ANSWER = 1000;

/**
 * Reads a list that may be longer than one answer. Without this, row 1,001 is
 * left out without an error, and a total is quietly too low.
 *
 * `read` is asked for the rows from one place to another, both included. Its
 * query needs a fixed order, or a row can come twice or not at all.
 */
export async function everyRow<Row>(
  read: (from: number, to: number) => PromiseLike<{ data: Row[] }>,
): Promise<Row[]> {
  const rows: Row[] = [];
  for (;;) {
    const from = rows.length;
    const { data } = await read(from, from + ROWS_PER_ANSWER - 1);
    rows.push(...data);
    if (data.length < ROWS_PER_ANSWER) return rows;
  }
}
