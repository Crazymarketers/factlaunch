export const RESET_EPOCH = 'fresh-search-20261126-1'
export const newSearchId = () => crypto.randomUUID()
export function resetDevelopmentStorage(local, session) {
  let cleared = false
  for (const [storage, keys] of [[local, ['validationHistory', 'validationExperiment']], [session, ['mirofishJourneyDraft']]]) {
    try {
      if (storage.getItem('mirofishFreshSearchEpoch') === RESET_EPOCH) continue
      for (const key of keys) {
        if (storage.getItem(key)) cleared = true
        storage.removeItem(key)
      }
      storage.setItem('mirofishFreshSearchEpoch', RESET_EPOCH)
    } catch { /* Storage may be disabled. */ }
  }
  return cleared
}
