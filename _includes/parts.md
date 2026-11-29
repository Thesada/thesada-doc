{%- assign c = include.current -%}
{% unless include.cta %}
{: .parts-strip }
Part of Thesada: {% if c == "overview" %}**How it fits together**{% else %}[How it fits together]({{ site.baseurl }}/overview.html){% endif %} · {% if c == "hardware" %}**Hardware**{% else %}[Hardware]({{ site.baseurl }}/hardware/){% endif %} · {% if c == "firmware" %}**Firmware**{% else %}[Firmware]({{ site.baseurl }}/firmware/){% endif %} · {% if c == "app" %}**Web App**{% else %}[Web App]({{ site.baseurl }}/app/){% endif %} · {% if c == "modules" %}**Modules**{% else %}[Modules]({{ site.baseurl }}/modules/){% endif %} · {% if c == "start" %}**Getting started**{% else %}[Getting started]({{ site.baseurl }}/getting-started.html){% endif %}
{% else %}
{: .parts-cta }
Want one for your place? [Join the waitlist](mailto:iot@hit-con.ca?subject=Waitlist%2C%20node%20kit) for the node kit, or write to [iot@hit-con.ca](mailto:iot@hit-con.ca?subject=Custom%20monitoring) about a custom setup.{% unless c == "overview" %} New here? Start with [how Thesada fits together]({{ site.baseurl }}/overview.html).{% endunless %}
{% endunless %}
