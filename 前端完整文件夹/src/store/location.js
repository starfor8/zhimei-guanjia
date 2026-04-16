export function saveLoc(username, loc) {
  if (!loc) return
  const key = 'locs_' + username
  const list = JSON.parse(localStorage.getItem(key) || '[]')
  if (!list.includes(loc)) list.push(loc)
  localStorage.setItem(key, JSON.stringify(list))
}

export function getLocs(username) {
  return JSON.parse(localStorage.getItem('locs_' + username) || '[]')
}