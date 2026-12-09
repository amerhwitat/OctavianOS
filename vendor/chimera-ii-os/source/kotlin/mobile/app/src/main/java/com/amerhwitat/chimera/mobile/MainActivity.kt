package com.amerhwitat.chimera.mobile

import android.app.Activity
import android.content.Intent
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.net.Uri
import android.net.nsd.NsdManager
import android.net.nsd.NsdServiceInfo
import android.net.wifi.WifiManager
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.provider.Settings
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import java.io.BufferedReader
import java.io.InputStreamReader
import java.net.HttpURLConnection
import java.net.InetAddress
import java.net.Proxy
import java.net.ProxySelector
import java.net.URI
import java.net.URL
import java.util.concurrent.Executors

/**
 * Functional mobile control surface. Every control is wrapped so a tap always
 * produces visible feedback instead of silently doing nothing. Network
 * diagnostics (public IP / ISP / blocking check) are opt-in and disclose the
 * public IP only to ipinfo.io and Cloudflare over HTTPS when the user taps the
 * diagnostic. VPN/proxy controls open Android's own settings; this app never
 * silently routes traffic or installs a VPN profile.
 */
class MainActivity : Activity() {
    private val worker = Executors.newSingleThreadExecutor()
    private val main = Handler(Looper.getMainLooper())
    private lateinit var output: TextView
    private lateinit var searchQuery: EditText
    private lateinit var rendezvousUrl: EditText
    private lateinit var status: TextView
    private var nsd: NsdManager? = null
    private var discovery: NsdManager.DiscoveryListener? = null
    private var multicastLock: WifiManager.MulticastLock? = null
    private val peers = linkedSetOf<String>()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        nsd = getSystemService(NSD_SERVICE) as NsdManager
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(24, 24, 24, 24)
        }
        val scroller = ScrollView(this)
        val page = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        val heading = TextView(this).apply {
            text = "Chimera II OS \u2014 Mobile"
            textSize = 25f
            setPadding(0, 0, 0, 12)
        }
        status = TextView(this).apply {
            text = "Ready \u2022 Network tools run only when requested"
            textSize = 14f
            setPadding(0, 0, 0, 16)
        }
        output = TextView(this).apply {
            text = "Tap a control below. The internet diagnostic queries the public IP/ISP provider only after you press it. A failed request alone does not prove ISP blocking \u2014 compare against a second network."
            textSize = 14f
            setTextIsSelectable(true)
            setPadding(12, 12, 12, 12)
        }
        page.addView(heading)
        page.addView(status)
        addButton(page, "Check internet, public IP & ISP blocking", ::checkInternet)
        searchQuery = EditText(this).apply {
            hint = "Search the internet"
            setSingleLine(true)
            setTextSize(16f)
        }
        page.addView(searchQuery)
        addButton(page, "Search the web", ::webSearch)
        addButton(page, "Open browser", ::openBrowser)
        rendezvousUrl = EditText(this).apply {
            hint = "Node directory URL (optional, e.g. https://host/nodes.json)"
            setSingleLine(true)
            setTextSize(14f)
        }
        page.addView(rendezvousUrl)
        addButton(page, "Discover nodes (LAN + internet)", ::startDiscovery)
        addButton(page, "Stop node discovery", ::stopDiscovery)
        addButton(page, "Android network settings", { openSettings(Settings.ACTION_WIRELESS_SETTINGS) })
        addButton(page, "Wi-Fi / proxy settings", { openSettings(Settings.ACTION_WIFI_SETTINGS) })
        addButton(page, "VPN settings", { openSettings(Settings.ACTION_VPN_SETTINGS) })
        addButton(page, "System settings", { openSettings(Settings.ACTION_SETTINGS) })
        page.addView(output)
        scroller.addView(page)
        root.addView(scroller)
        setContentView(root)
    }

    private fun addButton(parent: LinearLayout, label: String, action: () -> Unit) {
        val button = Button(this).apply {
            text = label
            isAllCaps = false
            setOnClickListener { safe(action) }
        }
        parent.addView(button, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT
        ).apply { bottomMargin = 6 })
    }

    private fun safe(action: () -> Unit) {
        try { action() } catch (t: Throwable) { show("Control failed: ${t.javaClass.simpleName}: ${t.message}") }
    }

    private fun show(message: String) {
        main.post {
            output.text = message
            status.text = "Updated \u2022 " + java.text.DateFormat.getTimeInstance().format(java.util.Date())
        }
    }

    private fun openSettings(action: String) {
        try {
            startActivity(Intent(action))
        } catch (_: Exception) {
            try { startActivity(Intent(Settings.ACTION_SETTINGS)) }
            catch (e: Exception) { show("No settings screen available: ${e.message}") }
        }
    }

    private fun webSearch() {
        val query = searchQuery.text.toString().trim()
        if (query.isBlank()) {
            show("Enter a search phrase first.")
            searchQuery.requestFocus()
            return
        }
        val url = "https://www.google.com/search?q=" + Uri.encode(query)
        try { startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url))) }
        catch (e: Exception) { show("No browser is available to open the search: ${e.message}") }
    }

    private fun openBrowser() {
        try { startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://www.google.com/"))) }
        catch (e: Exception) { show("No web browser is installed to open the page: ${e.message}") }
    }

    private fun transportLabel(caps: NetworkCapabilities?): String = when {
        caps?.hasTransport(NetworkCapabilities.TRANSPORT_VPN) == true -> "VPN"
        caps?.hasTransport(NetworkCapabilities.TRANSPORT_WIFI) == true -> "Wi-Fi"
        caps?.hasTransport(NetworkCapabilities.TRANSPORT_CELLULAR) == true -> "Cellular"
        caps?.hasTransport(NetworkCapabilities.TRANSPORT_ETHERNET) == true -> "Ethernet"
        else -> "Unknown / offline"
    }

    private fun describeProxy(): String = try {
        val selector = ProxySelector.getDefault()
        val proxies = selector?.select(URI("https://ipinfo.io"))
        val p = proxies?.firstOrNull()
        if (p != null && p.type() != Proxy.Type.DIRECT && p.address() != null) "${p.type()} ${p.address()}" else "none (direct)"
    } catch (_: Exception) { "none (direct)" }

    private fun httpProbe(url: String): String = try {
        val c = URL(url).openConnection() as HttpURLConnection
        c.connectTimeout = 7000
        c.readTimeout = 7000
        val code = c.responseCode
        c.disconnect()
        "HTTP $code"
    } catch (e: Exception) { "failed: ${e.javaClass.simpleName}" }

    private fun checkInternet() {
        status.text = "Checking connectivity, public IP and ISP\u2026"
        output.text = "Testing network state, DNS and HTTPS reachability\u2026"
        worker.execute {
            val sb = StringBuilder()
            val cm = getSystemService(CONNECTIVITY_SERVICE) as ConnectivityManager
            val network = cm.activeNetwork
            val caps = if (network != null) cm.getNetworkCapabilities(network) else null
            val validated = caps?.hasCapability(NetworkCapabilities.NET_CAPABILITY_VALIDATED) == true
            val captive = caps?.hasCapability(NetworkCapabilities.NET_CAPABILITY_CAPTIVE_PORTAL) == true
            val vpn = caps?.hasTransport(NetworkCapabilities.TRANSPORT_VPN) == true
            sb.append("Active transport: ").append(transportLabel(caps)).append('\n')
            sb.append("Android validated internet: ").append(validated).append('\n')
            sb.append("Captive portal reported: ").append(captive).append('\n')
            sb.append("VPN transport active: ").append(vpn).append('\n')
            sb.append("System proxy: ").append(describeProxy()).append('\n')
            for (host in listOf("ipinfo.io", "connectivitycheck.gstatic.com", "www.cloudflare.com")) {
                sb.append("DNS ").append(host).append(": ")
                try { sb.append(InetAddress.getAllByName(host).joinToString { it.hostAddress ?: "?" }) }
                catch (e: Exception) { sb.append("failed: ${e.javaClass.simpleName}") }
                sb.append('\n')
            }
            sb.append("HTTPS reachability: ").append(httpProbe("https://connectivitycheck.gstatic.com/generate_204")).append('\n')
            sb.append("Cloudflare HTTPS: ").append(httpProbe("https://www.cloudflare.com/cdn-cgi/trace")).append('\n')
            try {
                val c = URL("https://ipinfo.io/json").openConnection() as HttpURLConnection
                c.connectTimeout = 8000
                c.readTimeout = 8000
                c.setRequestProperty("Accept", "application/json")
                val body = c.inputStream.bufferedReader().use { it.readText() }
                c.disconnect()
                val json = org.json.JSONObject(body)
                sb.append('\n').append("Public IP: ").append(json.optString("ip", "unavailable")).append('\n')
                sb.append("ISP / ASN: ").append(json.optString("org", "unavailable")).append('\n')
                sb.append("Approximate region: ").append(json.optString("city", "")).append(", ")
                    .append(json.optString("region", "")).append(", ").append(json.optString("country", "")).append('\n')
            } catch (e: Exception) {
                sb.append("\nPublic IP / ISP lookup failed: ${e.javaClass.simpleName}: ${e.message}\n")
            }
            sb.append("\nISP blocking is not proven by a failed request \u2014 DNS or a captive portal can block one endpoint while the network works. Compare a second network, and use the VPN/proxy settings above. This lookup shares your public IP with ipinfo.io.")
            show(sb.toString())
        }
    }

    private fun startDiscovery() {
        stopDiscovery()
        peers.clear()
        val manager = nsd ?: return
        val directory = rendezvousUrl.text.toString().trim()

        if (directory.isNotBlank()) {
            worker.execute {
                try {
                    val c = URL(directory).openConnection() as HttpURLConnection
                    c.connectTimeout = 8000
                    c.readTimeout = 8000
                    c.setRequestProperty("Accept", "application/json")
                    val body = c.inputStream.bufferedReader().use { it.readText() }
                    c.disconnect()
                    val nodes = org.json.JSONArray(body)
                    synchronized(peers) {
                        for (i in 0 until nodes.length()) {
                            val node = nodes.getJSONObject(i)
                            peers.add("${node.optString("name", "node")} \u2014 ${node.optString("host", "?")}:${node.optInt("port", 0)}")
                        }
                    }
                    show("Internet nodes:\n" + synchronized(peers) { peers.joinToString("\n").ifBlank { "Directory returned no nodes" } })
                } catch (e: Exception) {
                    show("Internet directory query failed: ${e.javaClass.simpleName}: ${e.message}\n\nLAN discovery still runs. A directory server must be deployed for internet peers.")
                }
            }
        }

        val listener = object : NsdManager.DiscoveryListener {
            override fun onDiscoveryStarted(type: String) { show("Scanning local network for advertised _chimera-node._tcp services\u2026") }
            override fun onServiceFound(info: NsdServiceInfo) {
                try {
                    manager.resolveService(info, object : NsdManager.ResolveListener {
                        override fun onResolveFailed(service: NsdServiceInfo, errorCode: Int) {}
                        override fun onServiceResolved(service: NsdServiceInfo) {
                            val address = service.host?.hostAddress ?: "address unavailable"
                            synchronized(peers) { peers.add("${service.serviceName} \u2014 $address:${service.port}") }
                            show("Discovered nodes:\n" + synchronized(peers) { peers.joinToString("\n").ifBlank { "None found yet" } } +
                                "\n\nDiscovery is LAN-only unless a directory URL is set. Internet peers require a deployed rendezvous service.")
                        }
                    })
                } catch (_: Exception) {}
            }
            override fun onServiceLost(info: NsdServiceInfo) {}
            override fun onDiscoveryStopped(type: String) {}
            override fun onStartDiscoveryFailed(type: String, errorCode: Int) { show("LAN discovery failed to start (code $errorCode)."); stopDiscovery() }
            override fun onStopDiscoveryFailed(type: String, errorCode: Int) { show("LAN discovery stop failed (code $errorCode).") }
        }
        discovery = listener
        try {
            val wifi = getSystemService(WIFI_SERVICE) as WifiManager
            multicastLock = wifi.createMulticastLock("chimera-node-discovery").apply {
                setReferenceCounted(false)
                acquire()
            }
            manager.discoverServices("_chimera-node._tcp.", NsdManager.PROTOCOL_DNS_SD, listener)
            show("Scanning LAN for _chimera-node._tcp services\u2026" + if (directory.isBlank()) "" else "\nQuerying directory: $directory")
        } catch (e: Exception) {
            show("LAN discovery unavailable: ${e.message}")
        }
    }

    private fun stopDiscovery() {
        val listener = discovery
        if (listener != null) {
            try { nsd?.stopServiceDiscovery(listener) } catch (_: Exception) {}
            discovery = null
        }
        multicastLock?.let { lock -> if (lock.isHeld) lock.release() }
        multicastLock = null
    }

    override fun onDestroy() {
        stopDiscovery()
        worker.shutdownNow()
        super.onDestroy()
    }
}
