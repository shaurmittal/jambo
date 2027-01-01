/**
 * A question typed on Today, on its way to the Ask Jambo page.
 *
 * It waits here, in the browser's memory, and not in the address: an address
 * ends up in the history and in a server's logs, and what an owner asks is
 * theirs. The Ask page takes it once, when it opens.
 */
let waiting: string | null = null;

export function handOver(question: string) {
  waiting = question;
}

/** The question that is waiting, if there is one. After this it is gone. */
export function takeHandedOver(): string | null {
  const question = waiting;
  waiting = null;
  return question;
}
