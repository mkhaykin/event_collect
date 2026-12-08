function normalizeLocalDateTime(params, source, target) {
    const value = params.get(source);

    if (!value) return;

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) return;

    params.set(target, date.toISOString());
    params.delete(source);
}


(() => {
    // Защита от повторной регистрации
    if (window.__globalFiltersInitialized) {
        return;
    }

    window.__globalFiltersInitialized = true;

    document.body.addEventListener('htmx:config:request', (event) => {
        // перехватываем отправку и подменяем время на utc0,
        // так же меняем имя поля global_anchor -> global_anchor_utc
        const filters = document.getElementById('global-filters');

        if (!filters) return;

        const params = event.detail.ctx.request.body;

        if (!(params instanceof FormData)) return;

        const localDateTime = params.get('global_anchor');

        if (!localDateTime) return;

        const date = new Date(localDateTime);

        if (Number.isNaN(date.getTime())) {
            console.warn(
                '[GlobalFilters] Invalid datetime:',
                localDateTime
            );
            return;
        }

        normalizeLocalDateTime(
            params,
            'global_anchor',
            'global_anchor_utc'
        );
    });

    console.log('[GlobalFilters] Initialized');
})();
