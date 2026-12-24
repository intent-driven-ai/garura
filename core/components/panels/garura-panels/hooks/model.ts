import type { Parts } from '../types'

/** One part of a product model, as its index holds it. */
type Part = { id: string; title: string; intents: string[]; capability: string }
export type Model = Map<string, Part>

const kind = (id: string): string => id.slice(id.indexOf(':') + 1).split('-')[0]!

/** The live parts of a product model's index. One that was dropped or superseded is not there. */
const partsOf = (index: string): Part[] =>
  index.split(/^- (?=id: )/m).flatMap(text => {
    const id = text.match(/^id: *(\S+)/)?.[1] ?? ''
    if (!/^(bi|cap|fn)-/.test(id) || /^ +stage: *(dropped|superseded)/m.test(text)) return []
    const title = text.match(/^ +title: *(.+)$/m)?.[1]?.replace(/^['"]|['"]$/g, '') ?? id
    return [{
      id, title,
      intents: [...text.matchAll(/^ +- (bi-\d+) *$/gm)].map(one => one[1]!),
      capability: text.match(/^ +capability: *(\S+)/m)?.[1] ?? '',
    }]
  })

/** The models of a project: each part by its id for the main product, and as product:id for every one. */
export const modelOf = (indexes: [product: string, index: string][]): Model => {
  const model: Model = new Map()
  for (const [at, [product, index]] of indexes.entries())
    for (const part of partsOf(index)) {
      const known = { ...part, id: `${product}:${part.id}`, intents: part.intents.map(id => `${product}:${id}`),
        capability: part.capability && `${product}:${part.capability}` }
      model.set(known.id, known)
      if (at === 0) model.set(part.id, known)
    }
  return model
}

export type Served = { parts: Parts; intents: string[]; capability: string; missing: string[] }

/** An intent named by the person's words, `intent: their words`: the words, or undefined for any other part. */
export const wordsIn = (id: string): string | undefined => (id.startsWith('intent:') ? id.slice('intent:'.length).trim() : undefined)
const flat = (text: string): string => text.toLowerCase().split(/\s+/).join(' ').trim()

/** The intent of the model that has these words as its title, once it is there. */
export const intentBy = (model: Model, words: string): Part | undefined =>
  [...model.values()].find(part => kind(part.id) === 'bi' && flat(part.title) === flat(words))

/** What the model holds of the parts a piece of work names. Nothing is guessed: what nobody named is not there. */
export const servedIn = (model: Model, names: string[]): Served => {
  // words count as the intent of the model that has them as its title, once it is there
  const named = names.map(id => {
    const words = wordsIn(id)
    return words === undefined ? id : (intentBy(model, words)?.id ?? id)
  })
  const found = named.flatMap(id => model.get(id) ?? [])
  const features = found.filter(part => kind(part.id) === 'fn')
  const capabilities = [...found.filter(part => kind(part.id) === 'cap'), ...features.flatMap(part => model.get(part.capability) ?? [])]
  // What its features serve, the intent most of them serve first. A capability serves more than one piece of work does, so
  // its intents count only when no feature and no intent is named.
  const counts = new Map<string, number>()
  const itself = found.filter(part => kind(part.id) === 'bi').map(part => part.id)
  const byFeature = [...itself, ...features.flatMap(part => part.intents)]
  for (const id of byFeature.length > 0 ? byFeature : capabilities.flatMap(part => part.intents))
    if (model.has(id)) counts.set(id, (counts.get(id) ?? 0) + 1)
  const intents = [...counts].sort((a, b) => b[1] - a[1]).map(([id]) => model.get(id)!.title)
  const wanted = named.filter(id => kind(id) === 'fn')
  return {
    parts: { intent: intents.length > 0, capability: capabilities.length > 0, feature: wanted.length > 0 && wanted.every(id => model.has(id)) },
    intents,
    capability: capabilities[0]?.title ?? '',
    missing: named.filter(id => !model.has(id)).map(id => wordsIn(id) ?? id),
  }
}
