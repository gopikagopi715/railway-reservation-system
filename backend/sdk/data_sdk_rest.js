(function () {
  const API_BASE = (window.API_BASE || '').replace(/\/$/, '') || '';

  function api(path, options) {
    return fetch(API_BASE + path, {
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', ...(options && options.headers) },
      ...options
    });
  }

  let handler = null;

  window.dataSdk = {
    init: async function (h) {
      handler = h;
      try {
        const res = await api('/api/bookings');
        if (!res.ok) throw new Error(String(res.status));
        const list = await res.json();
        if (handler && typeof handler.onDataChanged === 'function') {
          handler.onDataChanged(list);
        }
        return { isOk: true };
      } catch (e) {
        console.error(e);
        if (handler && typeof handler.onDataChanged === 'function') {
          handler.onDataChanged([]);
        }
        return { isOk: false };
      }
    },

    create: async function (record) {
      try {
        const res = await api('/api/bookings', {
          method: 'POST',
          body: JSON.stringify(record)
        });
        if (!res.ok) {
          const err = await res.json().catch(function () { return {}; });
          console.error(err);
          return { isOk: false };
        }
        const created = await res.json();
        const refresh = await api('/api/bookings');
        if (refresh.ok && handler && typeof handler.onDataChanged === 'function') {
          handler.onDataChanged(await refresh.json());
        }
        return { isOk: true, record: created };
      } catch (e) {
        console.error(e);
        return { isOk: false };
      }
    },

    update: async function (record) {
      try {
        const id = record.__backendId;
        if (id == null) return { isOk: false };
        const res = await api('/api/bookings/' + encodeURIComponent(id), {
          method: 'PATCH',
          body: JSON.stringify({ status: record.status })
        });
        if (!res.ok) return { isOk: false };
        const refresh = await api('/api/bookings');
        if (refresh.ok && handler && typeof handler.onDataChanged === 'function') {
          handler.onDataChanged(await refresh.json());
        }
        return { isOk: true };
      } catch (e) {
        console.error(e);
        return { isOk: false };
      }
    }
  };
})();