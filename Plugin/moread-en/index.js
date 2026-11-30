'use strict';

/**
 * English UI: the translation itself lives in `ui.js` (the renderer script) so it
 * can run on both desktop and Android. The entry script only logs activation.
 */
module.exports = {
  activate(plugin) {
    plugin.log('English UI enabled: use More → English interface / 切换为中文 to switch.');
  },

  deactivate() {
    // The renderer script restores the original strings when the plugin stops.
  }
};
