# Add Task Modal: podklad pro replikaci prototypu

Tento dokument zachycuje podobu `AddTaskModal.vue` vcetne necommitnutych uprav
pred odstranenim prototypu z 16. 9. 2026. Je to historicky implementacni podklad,
ne popis aktualne nasazeneho modalu ani specifikace hotoveho vytvareni tasku.
Po jeho sepsani byl frontend vracen do stavu `f64b07a`, tedy pred commit
`1825c10` (`feat: add task modal prototype`). Samotny commit `1825c10` neobsahuje
vsechny zde popsane upravy, proto pro replikaci pouzij tento dokument.

## Skladba a zavislosti

- Vue SFC s `<script setup lang="ts">`, lokalni `ref`, odvozene `computed` a scoped CSS.
- Tailwind CSS 4; scoped styly pouzivaji `@reference "../../global.css"` a `@apply`.
- Sdilene komponenty: `frontend/src/components/ui/DropdownMenu.vue` a `Button.vue`.
- Ikony: `@lucide/vue`; font Geist, pomocny monospace Geist Mono.
- Enumy `TaskStatus`, `TaskPriority`, `TaskEffort` z `@/interfaces`.
- `useTeamsStore()` dodava nazev tymu podle `teamId`, `useAuthStore()` aktualniho uzivatele.
- Zadny task store, API request, upload ani Markdown renderer v prototypu neni.

Rodic `frontend/src/views/Layout.vue` drzi `addTaskTeamId` a `addTaskStatus`.
Modal se mountuje pres `v-if`, pokud ID tymu neni `null`. Dostava props
`teamId: number`, `addTaskStatus: AllowedStatus | null`; emituje pouze
`close-add-task-modal`. Rodic pri zavreni oba stavy vynuluje a pri zmene
vybraneho tymu modal zavre. Prototyp prop `addTaskStatus` ignoruje a zacina bez statusu.

## Rozlozeni

```text
viewport: native dialog + ztmaveny rozmazany backdrop
  form: max 720 px, svisly flex, zaoblene rohy
    hlavni blok (padding 12)
      [Nazev tymu > New task]                         [X]
      [Add title...                                    ]
      ================================================== 3px linka
      [Flag Priority] [Columns3 No status] [Biceps Effort]
      [Layers] [Frontend x] [Backend x] [+]
      [User Assignee | Reviewer v] [Calendar Due date | Review date v]
      ============================ ================================
    editor (padding 12 12 16)
      +------------------------------------------------+
      | [Write] [Preview]    H B I Link Code List Check Expand |
      | Add context, a clear outcome, or a few next steps... |
      |                                                |
      +------------------------------------------------+
    pripadna informace o prototypu
    footer
      [Paperclip] [Attachments]           [Reset] [+ Add task]
```

Na sirce pod `sm` (640 px) jsou lide a datumy pod sebou. Ostatni radky
s chips, toolbar a footer pouzivaji `flex-wrap`. Pri rozbaleni editoru se
cely hlavni blok skryje pres `v-show`, editor vyplni dostupnou vysku a footer zustava.
Nejde o prepnuti do fullscreen: sirka zustava nejvyse 720 px.

## Barvy

Hodnoty jsou z tehdejsiho `frontend/src/global.css`. Pro presnou replikaci
pozor na dva tokeny, ktere navrat pred commit zmeni: `surface-raised` bude
`#202124` a `surface-modal` bude `#27292d`, zatimco prototyp pouzival hodnoty nize.

| Token (prefix `--color-`) | Hodnota v prototypu | Pouziti |
| --- | --- | --- |
| `surface-canvas` | `#000000` | Backdrop a stiny |
| `surface-modal` | `#232529` | Hlavni plocha formulare |
| `surface-raised` | `#1d1e21` | Chips, editor, footer, menu, neaktivni podtrzeni |
| `surface-highlight` | `#2D2F34` | Hover, otevrene menu, aktivni zalozka |
| `surface-field` | `#101211` | Date input |
| `sidebar-highlight` | `#354A62` | Aktivni podtrzeni, focus editoru, avatar |
| `text-primary` | `rgba(235,237,242,1)` | Titulek, vybrane hodnoty |
| `text-secondary` | `rgba(235,237,242,0.8)` | Nazev tymu, popis, jmena souboru |
| `text-muted` | `rgba(235,237,242,0.6)` | Ikony, prazdna pole, pomocne texty |
| `text-subtle` | `rgba(255,255,255,0.5)` | Nadpisy sekci menu, poznamka preview |
| `text-placeholder` | `rgba(235,237,242,0.45)` | Placeholder titulku a popisu |
| `border-modal` | `rgb(255 255 255 / 12%)` | Obrys formulare/editoru a oddeleni footeru |
| `border-raised` | `rgba(154,161,174,0.18)` | Obrys dropdownu a seznamu priloh |
| `border-default` | `rgba(235,237,242,0.18)` | Datum, oddelovace |
| `border-focus` | `rgba(235,237,242,0.28)` | Focus outline a scrollbar |

Barevne varianty jsou standardni Tailwind tokeny (ponech tridy, nenahrazuj je
nahodnymi RGB aproximacemi):

| Volba | Ikona | Barva |
| --- | --- | --- |
| No status | CircleDashed v menu, Columns3 na prazdnem triggeru | muted v menu, primary na triggeru |
| Backlog | CircleDashed | primary |
| Todo | ListTodo | `text-blue-300` |
| In progress | Loader (bez animace) | `text-amber-300` |
| No priority | Minus v menu, Flag na prazdnem triggeru | muted v menu, primary na triggeru |
| Urgent | Flag | `text-red-300` |
| High | ArrowUp | `text-orange-300` |
| Medium | Minus | `text-amber-300` |
| Low | ArrowDown | `text-emerald-300` |
| XS / S / M / L / XL | BicepsFlexed na triggeru | emerald / blue / amber / orange / red, vse `300` |

Effort ma body `XS=1`, `S=2`, `M=3`, `L=5`, `XL=8`. Prazdna volba se v menu
jmenuje `Not estimated`, na triggeru `Effort`. Prazdna priorita ma trigger `Priority`.
Layers jsou lokalni fixtures: Frontend (`violet-400`), Backend (`emerald-400`),
UX (`orange-400`), Accessibility (`lime-400`), Web (`blue-400`), Mobile (`pink-400`).

## Rozmery a spacing

Prevod predpoklada vychozi 16px root font a Tailwind spacing jednotku 4 px.
`rounded-md=6 px`, `rounded-lg=8 px`, `rounded-xl=12 px`, `rounded-full` je pilulka.

| Cast | Tridy / presne hodnoty |
| --- | --- |
| Dialog | `fixed inset-0 m-0 h-dvh max-h-none w-screen max-w-none p-3 open:flex items-center justify-center bg-transparent`; 12 px kolem formulare |
| Backdrop | `bg-surface-canvas/40 backdrop-blur-xs` (cerna 40 %, blur 4 px) |
| Form | `max-h-full w-full max-w-[720px] flex flex-col overflow-y-auto rounded-xl border text-sm`; text 14/20 px |
| Stin form | `shadow-2xl shadow-surface-canvas/60`, standardne `0 25px 50px -12px` s cernou 60 % |
| Rozbaleny form | `h-[min(780px,90dvh)]`; hlavni blok skryt, editor `flex-1 min-h-0` |
| Hlavni blok | `p-3` = 12 px ze vsech stran |
| Header | `flex items-start justify-between gap-3`; breadcrumb gap 6 px, tym semibold, `New task` normal |
| Zavrit | Ikona X 20 px; `p-1.5 rounded-md` = 6 px padding |
| Title | `mt-3 mb-4 px-0 py-2 text-[32px] leading-9 font-semibold tracking-tight`; margin 12/16 px, padding 0/8 px, line-height 36 px, letter-spacing -0.025em |
| Title linka | Spodni border 3 px, `surface-raised`, pri focus `sidebar-highlight`; bez vnejsiho outline, placeholder pri focus `text-muted` |
| Radek vlastnosti | `flex flex-wrap gap-3` = 12 px mezera |
| Chip trigger | `min-h-8 gap-2 rounded-lg px-2 py-1.5 text-sm font-normal`; min. 32 px, padding 8/6 px, gap 8 px, raised pozadi |
| Layers radek | `mt-3 flex flex-wrap items-center gap-2` = horni margin 12 px, gap 8 px |
| Layer pilulka | `min-h-7 gap-1.5 rounded-full border py-0.5 pl-2.5 pr-1 text-xs`; min. 28 px, padding top/bottom 2, left 10, right 4 px; 12/16px text |
| Layer remove | Tlacitko 20 x 20 px, ikona X 12 px; hover highlight |
| Add layer | Tlacitko 32 x 32 px, radius 8 px, ikona Plus 16 px |
| Lide a datumy | `mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2 sm:gap-5`; margin 16 px, gap 12 / 20 px |
| Podtrzene pole | `min-h-10 w-full min-w-0 gap-2 rounded-t-lg rounded-b-none border-b-[3px] px-2 py-2 text-sm`; min. 40 px, padding 8 px, ikona 20 px |
| Editor sekce | `px-3 pt-3 pb-4` = left/right/top 12 px, bottom 16 px |
| Editor ramecek | `rounded-lg border bg-surface-raised`; focus-within border + 1px ring `sidebar-highlight` |
| Editor toolbar | `flex flex-wrap justify-between gap-2 p-2` = gap a padding 8 px |
| Zalozky | Vzajemny gap 4 px; `rounded-md px-3 py-1 text-xs` = padding 12/4 px |
| Format tlacitka | 28 x 28 px, radius 6 px, gap 2 px; ikony 16 px, stroke 1.75; expand stroke 1.5 |
| Oddelovac toolbaru | Sirka 1 px, vyska 16 px, horizontalni margin 4 px |
| Textarea / preview | `min-h-44 sm:min-h-48 p-3 flex-1`; min. 176 / 192 px, padding 12 px, line-height 24 px; textarea `resize-none` |
| Preview poznamka | `mt-4 text-xs text-text-subtle` = margin 16 px, 12/16px text |
| Prototype notice | `px-3 pb-3 text-xs text-text-secondary` |
| Footer | `mt-auto shrink-0 flex flex-wrap justify-between gap-3 border-t bg-surface-raised px-3 py-2.5`; padding 12/10 px, gap 12 px |
| Paperclip | Ikona 22 px, stroke 1.5, tlacitko padding 6 px |
| Attachment count | `px-1 py-1.5 text-sm` = padding 4/6 px |
| Reset | `rounded-lg px-3 py-2 text-sm text-text-primary`, hover highlight |
| Add task | `Button variant="glass" size="md"`, override `h-11 w-auto gap-2 rounded-lg px-3 text-base`; vyska 44 px, padding 12 px, Plus 18 px |

`Button.vue` zustava ve zdrojich a je kanonickym zdrojem glass efektu.
Jeho scoped `.btn-glass` nastavuje `gap: 10px` (prebije utility `gap-2`), text
`rgba(255,255,255,.72)`, border white 12 % (nahore 20 %), dve radialni bile
vrstvy 6 % a 4 % nad gradientem 160deg z `rgba(30,40,58,.9)` do
`rgba(12,16,24,.95)`. Backdrop je blur 24 px / saturate 160 %, inset stiny
`0 1px 0 white/15` a `0 -5px 12px black/40`. Hover zesvetluje text/border,
active skaluje na `.98`; presne pseudo-elementy a focus efekt znovu pouzij
ze sdilene komponenty, nevytvarej druhou kopii.

## Dropdowny a vnitrni pole

Pouzij `DropdownMenu` s `class` smerovanou na trigger tlacitko a `openClass="bg-surface-highlight"`.
Scoped upravy triggeru v modalu potrebuji `:deep(...)`, protoze jde o potomka komponenty.
Chip ikony maji 16 px, bez chevronu; menu ikony obvykle 17 px a stroke 1.5.
Priority/status/effort menu maji minimalni sirku 144 px, layers/lide 176 px.

Sdilene menu ma relativni wrapper, absolutni `ul` na z-index 50, overlay na 40.
Pri otevreni zmeri trigger: pokud je vice mista nahore nez dole, otevira nahoru;
pokud je vice mista vpravo nez vlevo, kotvi `left: 0`, jinak `right: 0`.
Odstup od triggeru je 4 px. `ul`: `w-max min-w-full max-w-[calc(100vw-2rem)]
max-h-80 overflow-y-auto p-1 gap-1 rounded-lg border border-border-raised
bg-surface-raised shadow-lg shadow-black/25`. Max. vyska 320 px, padding/gap 4 px.
Radky `li` maji radius 6 px, padding 8/6 px a hover/focus-within highlight.
`.menu-option` je `flex w-full items-center gap-2.5 text-left text-sm` (gap 10 px).
Vybrane priority/status/effort/layers maji highlight pozadi a `aria-pressed`.

**Nutna odchylka od obnoveneho DropdownMenu:** overlay se v prototypu renderoval
pri kazdem `isOpen`, nikoli jen `isOpen && hideOnClick`. Jinak menu s
`hideOnClick=false` nepujde zavrit kliknutim mimo. `hideOnClick` ma ridit pouze
zavreni po kliknuti dovnitr menu. Necommitnute props `caption` a `captionClass`
modal nepouzival a k jeho replikaci nejsou potreba.

- Priority, status a effort se po vyberu zaviraji.
- Layers pouziva `hideOnClick=false`, `iconOnly`, `hideChevron`; klik na volbu prepina clenstvi bez Ctrl. Pilulky se radi podle fixture seznamu, nikoli poradi kliknuti.
- Lide maji jedno menu se sekcemi Assignee a Reviewer. Kazda nabizi pouze prazdnou hodnotu a prihlaseneho uzivatele, nikoli seznam clenu tymu. Menu zustava otevrene.
- Sekce lidi: flex column, gap 2 px, padding 4 px; hlavicky uppercase 11 px semibold, `tracking-wider`, padding `4px 8px 2px` (top, horizontalne, bottom).
- Vnitrni tlacitka lidi maji vlastni padding 8/6 px a radius 6 px. Avatar je kruh 20 px, prvni pismeno username uppercase, text 12 px na `sidebar-highlight`.
- Oddelovac sekci: vyska 1 px, margin 4px 8px, padding 0, `border-default`.
- Datumy maji jedno menu s padding 8 px a dvousloupcovou grid s gap 12 px. I na mobilu zustavaji oba date inputy vedle sebe.
- Date input: `min-h-9 w-full min-w-0 rounded-md border bg-surface-field py-1.5 pl-2 pr-9 text-sm`, tedy min. 36 px, padding 6px 36px 6px 8px. `color-scheme: dark`.
- Nativni WebKit calendar indicator je skryty; vlastni chevron 16 px v tlacitku 28 px, `right:4px`, vertikalne centrovany, vola `input.showPicker()`.
- Podtrzene triggery pri hover/focus zesvetli pozadi a text, pri focus/otevreni maji modrosedou linku. Wrappery v grid maji `min-width:0`, text triggeru ma ellipsis.

## Prilohy

Skryty `<input type="file" multiple>` se otevre paperclipem. Vyber prida `File`
objekty do pole a vyprazdni input, aby slo znovu zvolit stejny soubor. Bez filtru,
deduplikace, omezeni velikosti nebo uploadu.

Vedle je text `Attachments`, `1 Attachment` nebo `N Attachments`. Pokud pole neni
prazdne, hover, focus nebo klik na tento text otevre seznam nad footerem.
Wrapper seznamu: `absolute bottom-full left-0 z-50 w-80 max-w-[calc(100vw-4rem)] pb-1`
(320 px, viewport minus 64 px, 4px prechodova mezera). `ul` ma max. vysku 240 px,
scroll, radius 8 px, border-raised, raised pozadi, padding 4 px a
`shadow-lg shadow-surface-canvas/25`.

Radek: flex, gap 8 px, padding 8/6 px, radius 6 px, hover/focus highlight.
FileText ikona 17 px; jmeno 14 px s ellipsis a `title`; druhy radek 12 px muted
obsahuje MIME (nebo `Unknown type`), prostredni tecku a velikost.
Od 1 MiB ukazuj MB s jednim desetinnym mistem, jinak `max(1, ceil(bytes/1024)) KB`.
Remove tlacitko ma padding 4 px a X 14 px. Jen pro `(hover:hover) and (pointer:fine)`
je pruhledne do hover/focus radku; na dotyku zustava viditelne.

Menu se zavira pri opusteni mysi, focusu mimo wrapper nebo kliknuti na formular.
Wrapper ma `click.stop`, aby vnitrni kliky menu nezaviraly. Escape pri otevrenem
seznamu zastavi propagaci/default a zavre jen seznam; focus vrati na pocet.
Po smazani prilohy se po `nextTick` fokusuje pocet, po smazani posledni paperclip.

## PSEUDO-CODE

```typescript
props = { teamId, addTaskStatus } // status prop je v tomto prototypu nepouzity
emit = closeAddTaskModal
teamName = computed(findTeam(teamId)?.name ?? '')

state = {
  title: '', description: '', status: null, priority: null, effort: null,
  assignee: null, reviewer: null, dueDate: '', reviewDate: '',
  selectedLayers: [], attachments: [], attachmentsOpen: false,
  editorTab: 'write', editorExpanded: false, prototypeNotice: false
}
refs = { dialog, form, titleInput, descriptionInput, dueDateInput,
         reviewDateInput, attachmentInput, attachmentButton, attachmentCount }

onMounted(() => dialog.showModal())
onDialogCancel(event) { event.preventDefault(); emit(closeAddTaskModal) }
onDialogClick(event) { if (event.target === dialog) emit(closeAddTaskModal) }
onCloseButton() { emit(closeAddTaskModal) }
onCtrlOrCmdEnter(event) { event.preventDefault(); form.requestSubmit() }

peopleText = bothPeople ? assignee + ' · ' + reviewer
                       : assignee ?? reviewer ?? 'Assignee | Reviewer'
datesText = bothDates ? dueDate + ' · ' + reviewDate
                     : dueDate || reviewDate || 'Due date | Review date'
activeLayers = layerOptions.filter(layer => selectedLayers.includes(layer.name))

selectLayer(name) {
  selectedLayers = includes(name) ? without(name) : [...selectedLayers, name]
}

async formatDescription(tool) {
  start = textarea?.selectionStart ?? description.length
  end = textarea?.selectionEnd ?? start
  selected = description.slice(start, end) || tool.placeholder
  description = description.slice(0, start) + tool.before + selected
                + tool.after + description.slice(end)
  await nextTick()
  textarea.focus()
  textarea.setSelectionRange(start + tool.before.length,
                            start + tool.before.length + selected.length)
}

resetForm() {
  clear title, description, dates, people, status, priority, effort
  selectedLayers = []; attachments = []
  attachmentsOpen = false; prototypeNotice = false; fileInput.value = ''
  titleInput.focus()
  // editorTab a editorExpanded se NERESETUJI
}

async submit(event) {
  event.preventDefault() // form ma novalidate
  if (!title.trim()) {
    editorExpanded = false
    await nextTick()
    titleInput.focus()
    return
  }
  prototypeNotice = true
  // Jen hlaska "Design preview only. Nothing was saved or uploaded."
  // Zadny request, zavreni, reset ani emit payloadu.
}
```

```html
<dialog ref="dialog" aria-labelledby="add-task-title">
  <form novalidate @submit.prevent="submit" @click="attachmentsOpen = false">
    <div v-show="!editorExpanded" class="p-3">
      <header><!-- teamName > New task; close button --></header>
      <input v-model="title" required maxlength="255" autocomplete="off" />
      <div class="flex flex-wrap gap-3"><!-- Priority, Status, Effort --></div>
      <div><!-- Layers label, selected pills, persistent multiselect + --></div>
      <div class="people-dates grid grid-cols-1 sm:grid-cols-2">
        <!-- persistent people dropdown; persistent dates dropdown -->
      </div>
    </div>
    <section :class="{ 'flex-1': editorExpanded }">
      <div class="editor" :class="{ 'flex-1': editorExpanded }">
        <div class="toolbar"><!-- Write/Preview, format tools, expand --></div>
        <textarea v-show="editorTab === 'write'" v-model="description" />
        <div v-if="editorTab === 'preview'">
          <p class="whitespace-pre-wrap">{{ description || 'Nothing to preview yet.' }}</p>
          <p>Plain-text preview in this design prototype.</p>
        </div>
      </div>
    </section>
    <p v-if="prototypeNotice" role="status">Design preview only. Nothing was saved or uploaded.</p>
    <footer><!-- hidden file input; attachment picker/list; Reset; Add task --></footer>
  </form>
</dialog>
```

Toolbar je seznam dat, ne editorova knihovna:

| Akce / ikona | Prefix | Suffix | Prazdny vyber nahradi |
| --- | --- | --- | --- |
| Heading | `### ` | prazdny | `Heading` |
| Bold | `**` | `**` | `bold text` |
| Italic | `_` | `_` | `italic text` |
| Link | `[` | `](https://)` | `link text` |
| Code | jeden backtick | jeden backtick | `code` |
| List | `- ` | prazdny | `List item` |
| ListChecks | `- [ ] ` | prazdny | `To do` |

V Preview jsou formatovaci tlacitka disabled (`pointer-events-none`, opacity 30 %).
Preview vypisuje escapovany text Vue interpolaci, nikoli HTML nebo Markdown.
Expand prepina `Maximize2`/`Minimize2`; nepremountuje textarea a nemeni rozepsany text.

## Focus a hranice prototypu

- Native `showModal()` poskytuje modalni top layer; nema vlastni Teleport ani vlastni focus trap.
- Pri otevreni je `autofocus` na breadcrumb wrapperu s `tabindex="-1"`, nikoli na titulku.
- Tlacitka maji `cursor:pointer`; focus-visible outline 1 px, offset 2 px, `border-focus`. Date input ma stejny outline.
- Textarea nema vlastni outline; focus indikuje ramecek editoru. Icon-only tlacitka maji popisky, dekorativni ikony `aria-hidden`.
- Title ma `required` a `maxlength=255`, ale `novalidate` vypina nativni submit validaci; rucne se overuje jen neprazdny trim.
- Reset neskryje rozbaleny editor a neprepne Preview na Write; fokus titulku proto muze mirit do skryte casti. To je zaznam chovani, ne doporuceni pro produkci.
- Datum nema kontrolu poradi nebo povinnosti. Dropdown neni plnohodnotny listbox s implementovanou navigaci sipkami.
- Prototyp nema dirty-form potvrzeni, loading/error stavy, perzistenci ani upload. Zavrenim se lokalni stav zahodi.

## Postup replikace

1. Zachovej rodicovsky kontrakt v `Layout.vue`; postav native dialog a geometrii podle tabulek.
2. Nastav zaznamenane barvy modal/raised (zvaz dopad globalnich tokenu na zbytek aplikace).
3. Pridej lokalni state, chips, vrstvy a kombinovana menu; u DropdownMenu uprav podminku overlaye popsanou vyse.
4. Pridej textovy editor, formatovaci data, preview a expand; nepocitej s Markdown parserem.
5. Pridej lokalni prilohy, jejich popover a focus chovani, Reset a prototypovy submit.
6. Over desktop i sirku pod 640 px, dlouhy tym/title/jmeno souboru, wrap, scroll, focus, Escape a Ctrl/Cmd+Enter.
7. Over vsechny volby, multiselect bez Ctrl, oba datumy, mazani posledni prilohy a zachovani textu pri prepinani editoru.
8. Skutecne vytvareni tasku navrhni zvlast: tento dokument nezavadi API kontrakt pro nove polozky. Obnoveny puvodni modal odesila jen `team_id`, `title`, `status`, `should_review: false`.
