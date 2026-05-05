(function () {
  const defaultConfig = {
    app_title: 'Railway Reservation System',
    hero_heading: 'Book Your Journey',
    hero_subtext: 'Fast, reliable rail travel across the country',
    background_color: '#F4F1EC',
    surface_color: '#FFFFFF',
    text_color: '#0F4C75',
    primary_action_color: '#D4A843',
    secondary_action_color: '#6B7280'
  };

  window.elementSdk = {
    config: { ...defaultConfig },
    init: function (opts) {
      if (opts && typeof opts.onConfigChange === 'function') {
        opts.onConfigChange({ ...this.config });
      }
    },
    setConfig: function (partial) {
      Object.assign(this.config, partial || {});
    }
  };
})();