(function () {
  const SDK = window.__HERMES_PLUGIN_SDK__;
  const React = SDK.React;
  const plugins = window.__HERMES_PLUGINS__;
  function YieldChat() {
    React.useEffect(function () {
      window.top.location.assign('/');
    }, []);
    return React.createElement('p', null, '채팅으로 이동합니다…');
  }
  plugins.register('yield', YieldChat);
})();
