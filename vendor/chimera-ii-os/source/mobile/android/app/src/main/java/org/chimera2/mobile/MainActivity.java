package org.chimera2.mobile;

import android.app.Activity;
import android.content.Intent;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.net.Uri;
import android.net.nsd.NsdManager;
import android.net.nsd.NsdServiceInfo;
import android.net.wifi.WifiManager;
import android.os.Bundle;
import android.provider.Settings;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.InetAddress;
import java.net.Proxy;
import java.net.ProxySelector;
import java.net.URI;
import java.net.URL;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * Functional Android control surface for Chimera II OS.
 *
 * <p>Every control is wrapped so a tap always produces visible feedback instead
 * of silently doing nothing. Network diagnostics (public IP / ISP / blocking
 * check) run only when the user taps the diagnostic button, and disclose the
 * public IP to ipinfo.io / Cloudflare over HTTPS. VPN and proxy changes remain
 * in Android's own settings; this app never silently routes traffic or installs
 * a VPN profile.
 */
public final class MainActivity extends Activity {
    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private TextView output, status;
    private EditText searchQuery, rendezvousUrl;
    private NsdManager nsd;
    private NsdManager.DiscoveryListener discovery;
    private WifiManager.MulticastLock multicastLock;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        nsd = (NsdManager) getSystemService(NSD_SERVICE);

        LinearLayout page = new LinearLayout(this);
        page.setOrientation(LinearLayout.VERTICAL);
        page.setPadding(24, 24, 24, 24);

        ScrollView scroll = new ScrollView(this);
        scroll.addView(page);
        setContentView(scroll);

        TextView title = new TextView(this);
        title.setText("Chimera II OS Mobile");
        title.setTextSize(25);
        page.addView(title);

        status = new TextView(this);
        status.setText("Ready \u2022 Network tools run only when requested");
        status.setPadding(0, 0, 0, 14);
        page.addView(status);

        add(page, "Check internet, public IP & ISP blocking", this::checkInternet);

        searchQuery = new EditText(this);
        searchQuery.setSingleLine(true);
        searchQuery.setHint("Search the internet");
        page.addView(searchQuery);
        add(page, "Search the web", this::searchWeb);
        add(page, "Open browser", this::openBrowser);

        rendezvousUrl = new EditText(this);
        rendezvousUrl.setSingleLine(true);
        rendezvousUrl.setHint("Node directory URL (optional, e.g. https://host/nodes.json)");
        page.addView(rendezvousUrl);
        add(page, "Discover nodes (LAN + internet)", this::discover);
        add(page, "Stop node discovery", this::stopDiscovery);

        add(page, "Android network settings", () -> settings(Settings.ACTION_WIRELESS_SETTINGS));
        add(page, "Wi-Fi / proxy settings", () -> settings(Settings.ACTION_WIFI_SETTINGS));
        add(page, "VPN settings", () -> settings(Settings.ACTION_VPN_SETTINGS));
        add(page, "System settings", () -> settings(Settings.ACTION_SETTINGS));

        output = new TextView(this);
        output.setTextIsSelectable(true);
        output.setPadding(12, 18, 12, 18);
        output.setText("Tap a control above. The internet diagnostic shares your public IP with ipinfo.io and Cloudflare only after you press it. A failed request alone does not prove ISP blocking \u2014 compare against a second network.");
        page.addView(output);
    }

    /** Add a full-width button whose action can never crash or silently no-op. */
    private void add(LinearLayout page, String label, Runnable action) {
        Button b = new Button(this);
        b.setText(label);
        b.setAllCaps(false);
        b.setLayoutParams(new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT));
        b.setOnClickListener(v -> safe(action));
        page.addView(b);
    }

    private void safe(Runnable action) {
        try {
            action.run();
        } catch (Throwable t) {
            show("Control failed: " + t.getClass().getSimpleName() + ": " + t.getMessage());
        }
    }

    private void show(String message) {
        runOnUiThread(() -> {
            output.setText(message);
            status.setText("Updated \u2022 " + java.text.DateFormat.getTimeInstance().format(new java.util.Date()));
        });
    }

    private void settings(String action) {
        try {
            startActivity(new Intent(action));
        } catch (Exception e) {
            try { startActivity(new Intent(Settings.ACTION_SETTINGS)); }
            catch (Exception e2) { show("No settings screen available: " + e2.getMessage()); }
        }
    }

    private void openBrowser() {
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse("https://www.google.com/")));
        } catch (Exception e) {
            show("No web browser is installed to open the page: " + e.getMessage());
        }
    }

    private void searchWeb() {
        String query = searchQuery == null ? "" : searchQuery.getText().toString().trim();
        if (query.isEmpty()) {
            show("Enter a search phrase first.");
            if (searchQuery != null) searchQuery.requestFocus();
            return;
        }
        String url = "https://www.google.com/search?q=" + Uri.encode(query);
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url)));
        } catch (Exception e) {
            show("No browser is available to open the search: " + e.getMessage());
        }
    }

    private void checkInternet() {
        status.setText("Checking network, public IP and ISP\u2026");
        worker.execute(() -> {
            StringBuilder r = new StringBuilder();

            // --- Transport / VPN / captive portal state ---
            String transport = "Unknown / offline";
            boolean validated = false, captive = false, vpn = false;
            try {
                ConnectivityManager cm = (ConnectivityManager) getSystemService(CONNECTIVITY_SERVICE);
                Network n = cm.getActiveNetwork();
                NetworkCapabilities c = n == null ? null : cm.getNetworkCapabilities(n);
                if (c != null) {
                    if (c.hasTransport(NetworkCapabilities.TRANSPORT_VPN)) { transport = "VPN"; vpn = true; }
                    else if (c.hasTransport(NetworkCapabilities.TRANSPORT_WIFI)) transport = "Wi-Fi";
                    else if (c.hasTransport(NetworkCapabilities.TRANSPORT_CELLULAR)) transport = "Cellular";
                    else if (c.hasTransport(NetworkCapabilities.TRANSPORT_ETHERNET)) transport = "Ethernet";
                    validated = c.hasCapability(NetworkCapabilities.NET_CAPABILITY_VALIDATED);
                    captive = c.hasCapability(NetworkCapabilities.NET_CAPABILITY_CAPTIVE_PORTAL);
                }
            } catch (Exception e) {
                r.append("Network state error: ").append(e.getMessage()).append('\n');
            }
            r.append("Active transport: ").append(transport).append('\n');
            r.append("Android validated internet: ").append(validated).append('\n');
            r.append("Captive portal reported: ").append(captive).append('\n');
            r.append("VPN transport active: ").append(vpn).append('\n');

            // --- System proxy ---
            r.append("System proxy: ").append(describeProxy()).append('\n');

            // --- DNS resolution ---
            for (String host : new String[]{"ipinfo.io", "connectivitycheck.gstatic.com", "www.cloudflare.com"}) {
                try {
                    StringBuilder addresses = new StringBuilder();
                    for (InetAddress address : InetAddress.getAllByName(host)) {
                        if (addresses.length() > 0) addresses.append(", ");
                        addresses.append(address.getHostAddress());
                    }
                    r.append("DNS ").append(host).append(": ").append(addresses).append('\n');
                } catch (Exception e) {
                    r.append("DNS ").append(host).append(" failed: ").append(e.getClass().getSimpleName()).append('\n');
                }
            }

            // --- HTTPS reachability (two independent endpoints) ---
            r.append("HTTPS reachability: ").append(httpProbe("https://connectivitycheck.gstatic.com/generate_204")).append('\n');
            r.append("Cloudflare HTTPS: ").append(httpProbe("https://www.cloudflare.com/cdn-cgi/trace")).append('\n');

            // --- Public IP / ISP ---
            try {
                HttpURLConnection c = (HttpURLConnection) new URL("https://ipinfo.io/json").openConnection();
                c.setConnectTimeout(8000);
                c.setReadTimeout(8000);
                c.setRequestProperty("Accept", "application/json");
                StringBuilder body = new StringBuilder();
                try (BufferedReader br = new BufferedReader(new InputStreamReader(c.getInputStream()))) {
                    String line;
                    while ((line = br.readLine()) != null) body.append(line);
                }
                JSONObject j = new JSONObject(body.toString());
                r.append('\n').append("Public IP: ").append(j.optString("ip", "unavailable")).append('\n');
                r.append("ISP / ASN: ").append(j.optString("org", "unavailable")).append('\n');
                r.append("Approximate region: ").append(j.optString("city", "")).append(", ")
                        .append(j.optString("region", "")).append(", ").append(j.optString("country", "")).append('\n');
                c.disconnect();
            } catch (Exception e) {
                r.append("\nPublic IP / ISP lookup failed: ").append(e.getClass().getSimpleName()).append(": ").append(e.getMessage()).append('\n');
            }

            r.append("\nISP blocking is not proven by a failed request \u2014 DNS or a captive portal can block one endpoint while the network works. Compare a second network, and use the VPN/proxy settings above. This lookup shares your public IP with ipinfo.io.");
            show(r.toString());
        });
    }

    private String describeProxy() {
        try {
            ProxySelector selector = ProxySelector.getDefault();
            if (selector != null) {
                List<Proxy> proxies = selector.select(new URI("https://ipinfo.io"));
                if (proxies != null && !proxies.isEmpty()) {
                    Proxy p = proxies.get(0);
                    if (p.type() != Proxy.Type.DIRECT && p.address() != null) {
                        return p.type() + " " + p.address();
                    }
                }
            }
        } catch (Exception ignored) {}
        return "none (direct)";
    }

    private String httpProbe(String url) {
        try {
            HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
            c.setConnectTimeout(7000);
            c.setReadTimeout(7000);
            int code = c.getResponseCode();
            c.disconnect();
            return "HTTP " + code;
        } catch (Exception e) {
            return "failed: " + e.getClass().getSimpleName();
        }
    }

    private void discover() {
        stopDiscovery();
        final StringBuilder found = new StringBuilder();
        final String directory = rendezvousUrl == null ? "" : rendezvousUrl.getText().toString().trim();

        // Internet directory (optional, user-supplied). Honest: works only if a
        // rendezvous/directory service is actually deployed at that URL.
        if (!directory.isEmpty()) {
            worker.execute(() -> {
                try {
                    HttpURLConnection c = (HttpURLConnection) new URL(directory).openConnection();
                    c.setConnectTimeout(8000);
                    c.setReadTimeout(8000);
                    c.setRequestProperty("Accept", "application/json");
                    StringBuilder body = new StringBuilder();
                    try (BufferedReader br = new BufferedReader(new InputStreamReader(c.getInputStream()))) {
                        String line;
                        while ((line = br.readLine()) != null) body.append(line);
                    }
                    c.disconnect();
                    JSONArray nodes = new JSONArray(body.toString());
                    synchronized (found) {
                        for (int i = 0; i < nodes.length(); i++) {
                            JSONObject node = nodes.getJSONObject(i);
                            found.append("\n").append(node.optString("name", "node"))
                                 .append(" \u2014 ").append(node.optString("host", "?"))
                                 .append(":").append(node.optInt("port", 0));
                        }
                    }
                    show("Internet nodes:\n" + (found.length() == 0 ? "Directory returned no nodes" : found.toString().trim()));
                } catch (Exception e) {
                    show("Internet directory query failed: " + e.getClass().getSimpleName() + ": " + e.getMessage()
                            + "\n\nLAN discovery still runs. A directory server must be deployed for internet peers.");
                }
            });
        }

        // LAN mDNS discovery.
        discovery = new NsdManager.DiscoveryListener() {
            @Override public void onDiscoveryStarted(String type) {
                runOnUiThread(() -> status.setText("Discovering local _chimera-node._tcp peers\u2026"));
            }
            @Override public void onServiceFound(NsdServiceInfo info) {
                try {
                    nsd.resolveService(info, new NsdManager.ResolveListener() {
                        @Override public void onResolveFailed(NsdServiceInfo s, int code) {}
                        @Override public void onServiceResolved(NsdServiceInfo s) {
                            synchronized (found) {
                                found.append("\n").append(s.getServiceName()).append(" \u2014 ")
                                     .append(s.getHost() == null ? "?" : s.getHost().getHostAddress())
                                     .append(":").append(s.getPort());
                            }
                            show("Discovered nodes:" + found + "\n\nDiscovery is LAN-only unless a directory URL is set. Internet peers require a deployed rendezvous service.");
                        }
                    });
                } catch (Exception ignored) {}
            }
            @Override public void onServiceLost(NsdServiceInfo info) {}
            @Override public void onDiscoveryStopped(String type) {}
            @Override public void onStartDiscoveryFailed(String type, int code) {
                runOnUiThread(() -> status.setText("LAN discovery failed: " + code));
                stopDiscovery();
            }
            @Override public void onStopDiscoveryFailed(String type, int code) {
                runOnUiThread(() -> status.setText("Stop discovery failed: " + code));
            }
        };
        try {
            WifiManager wifi = (WifiManager) getApplicationContext().getSystemService(WIFI_SERVICE);
            multicastLock = wifi.createMulticastLock("chimera-node-discovery");
            multicastLock.setReferenceCounted(false);
            multicastLock.acquire();
            nsd.discoverServices("_chimera-node._tcp.", NsdManager.PROTOCOL_DNS_SD, discovery);
            show("Scanning LAN for _chimera-node._tcp services\u2026" + (directory.isEmpty() ? "" : "\nQuerying directory: " + directory));
        } catch (Exception e) {
            show("LAN discovery unavailable: " + e.getMessage());
        }
    }

    private void stopDiscovery() {
        if (discovery != null) {
            try { nsd.stopServiceDiscovery(discovery); } catch (Exception ignored) {}
            discovery = null;
        }
        if (multicastLock != null) {
            try { if (multicastLock.isHeld()) multicastLock.release(); } catch (Exception ignored) {}
            multicastLock = null;
        }
    }

    @Override protected void onDestroy() {
        stopDiscovery();
        worker.shutdownNow();
        super.onDestroy();
    }
}
