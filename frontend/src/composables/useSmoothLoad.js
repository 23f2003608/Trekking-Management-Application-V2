/**
 * Prevents sub-frame loading flashes on fast/cached API responses by ensuring
 * a brief, consistent minimum transition window before crossfading data in.
 */
export async function withSmoothDelay(taskFn, minMs = 240) {
  const start = performance.now()
  try {
    return await taskFn()
  } finally {
    const elapsed = performance.now() - start
    if (elapsed < minMs) {
      await new Promise((resolve) => setTimeout(resolve, minMs - elapsed))
    }
  }
}
