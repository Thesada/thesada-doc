{%- assign c = include.current -%}
{% unless include.cta %}
{: .parts-strip }
Part of Thesada: {% if c == "overview" %}**How it fits together**{% else %}[How it fits together]({{ site.baseurl }}/overview.html){% endif %} · {% if c == "hardware" %}**Hardware**{% else %}[Hardware]({{ site.baseurl }}/hardware/){% endif %} · {% if c == "firmware" %}**Firmware**{% else %}[Firmware]({{ site.baseurl }}/firmware/){% endif %} · {% if c == "app" %}**Web App**{% else %}[Web App]({{ site.baseurl }}/app/){% endif %} · {% if c == "modules" or c == "applications" %}**Applications**{% else %}[Applications]({{ site.baseurl }}/applications/){% endif %} · {% if c == "start" %}**Getting started**{% else %}[Getting started]({{ site.baseurl }}/getting-started.html){% endif %}
{% else %}
{: .parts-cta }
Want one for your place? See [hit-con.ca/monitoring](https://hit-con.ca/monitoring/) for monitoring and custom setups.{% unless c == "overview" %} New here? Start with [how Thesada fits together]({{ site.baseurl }}/overview.html).{% endunless %}
{% endunless %}
