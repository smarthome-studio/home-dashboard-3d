/* ── HA에서 온 기기 상태가 들어오는 문 ──
   기기 통합마다 속성의 꼴이 조금씩 다르고(숫자가 글자로, 목록이 null로, 이름이 숫자로) 가끔 틀린 것도 옵니다. 쓰는 자리마다 막으면 반드시 빠지는 곳이 생기므로,
   카드와 편집 화면이 hass를 받을 때 여기를 한 번 지나게 합니다. 지난 뒤에는 표에 적힌 속성이 "맞는 꼴이거나 아예 없거나" 둘 중 하나입니다.
   꼴이 모두 맞는 상태는 받은 그대로 돌려줍니다(바뀌었는지를 같은 객체인지로 보기 때문). 고친 것은 기억해 두어 같은 상태에는 늘 같은 것을 줍니다. */
const { GATE, RAWH } = (() => {
  const NUM = /^(brightness|percentage|percentage_step|(min_|max_)?color_temp_kelvin|(current_|min_|max_)?humidity|target_humidity_step|(current_)?temperature|(min|max)_temp|target_temp_(low|high|step)|current_(tilt_)?position|volume_level|battery_level|cleaning_progress|cleaned_area|supported_features|elevation|azimuth|wind_speed|wind_bearing|uv_index)$/;
  const LIST = /^(\w+_modes|\w+_list|options)$/, TEXT = /^(friendly_name|device_class|state_class|unit_of_measurement|entity_picture|entity_picture_local|icon|source|app_name|media_(title|artist)|fan_speed|hvac_action|event_type|title|color_mode|mode|(fan|preset|swing|swing_horizontal)_mode|wind_speed_unit)$/, NUMS = /^(hs|rgb|xy|rgbw|rgbww)_color$/;
  const txt = (v) => (typeof v === 'string' ? v : typeof v === 'number' && Number.isFinite(v) ? String(v) : undefined), nul = (v) => v === null || v === undefined;
  const num = (v) => { const x = typeof v === 'string' && v.trim() ? +v : v; return typeof x === 'number' && Number.isFinite(x) ? x : undefined; };
  const fit = (k, v) => {
    if (nul(v)) return v; if (NUM.test(k)) return num(v); if (TEXT.test(k)) return txt(v);
    if (LIST.test(k)) return !Array.isArray(v) ? undefined : v.every((q) => typeof q === 'string') ? v : v.map(txt).filter((q) => q !== undefined);
    if (NUMS.test(k)) return Array.isArray(v) && v.every((q) => typeof q === 'number' && Number.isFinite(q)) ? v : undefined;
    if (k === 'vacuum_position') return num(v?.x) !== undefined && num(v?.y) !== undefined ? v : undefined; return v;
  };
  const ob = (v) => v !== null && typeof v === 'object' && !Array.isArray(v), seen = new WeakMap(), sts = new WeakMap(), hs = new WeakMap(), raw = new WeakMap();
  const one = (s, id) => {
    if (!ob(s)) return undefined; let r = seen.get(s); if (r) return r; r = s; const a = ob(s.attributes) ? s.attributes : {}; let b = a;
    for (const k in a) { const v = fit(k, a[k]); if (v !== a[k]) { if (b === a) b = { ...a }; if (v === undefined) delete b[k]; else b[k] = v; } }
    if (b !== s.attributes || typeof s.state !== 'string') r = { ...s, entity_id: s.entity_id ?? id, state: nul(s.state) ? 'unknown' : txt(s.state) ?? 'unknown', attributes: b }; seen.set(s, r); return r;
  };
  const states = (S) => { S = ob(S) ? S : {}; let p = sts.get(S); if (!p) sts.set(S, (p = new Proxy(S, { get: (t, k) => (typeof k === 'string' && Object.hasOwn(t, k) ? one(t[k], k) : t[k]) }))); return p; };
  return {
    GATE: (h) => { if (!ob(h) || raw.has(h)) return h; let p = hs.get(h); if (!p) { p = new Proxy(h, { get: (t, k) => (k === 'states' ? states(t.states) : t[k]) }); hs.set(h, p); raw.set(p, h); } return p; },
    /* HA의 카드에 건넬 때는 받은 그대로 */ RAWH: (h) => raw.get(h) ?? h
  };
})();
