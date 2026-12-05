{%- if site.search_enabled != false %}
// Holds the theme's search index request until the search box gets focus,
// so a page load does not build the lunr index (the mobile TBT long task).
(function lazySearchIndex(proto) {
  var url = '{{ "assets/js/search-data.json" | relative_url }}', open = proto.open;
  proto.open = function (method, target) {
    if (target === url) {
      proto.open = open;
      var xhr = this;
      xhr.send = function () {
        var args = arguments, input = document.getElementById('search-input');
        var go = function () { proto.send.apply(xhr, args); };
        if (!input || document.activeElement === input) return go();
        input.addEventListener('focus', function () {
          xhr.addEventListener('load', function () {
            if (document.activeElement === input) input.dispatchEvent(new Event('focus'));
          });
          go();
        }, { once: true });
      };
    }
    return open.apply(this, arguments);
  };
})(XMLHttpRequest.prototype);
{%- endif %}
