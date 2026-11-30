# Sets last_modified_at on every page from git, else the file mtime, so jekyll-sitemap writes <lastmod>.
require "open3"
require "time"

Jekyll::Hooks.register :pages, :post_init do |page|
  next if page.data["last_modified_at"]
  path = File.join(page.site.source, page.relative_path)
  next unless File.file?(path)
  begin
    out, status = Open3.capture2("git", "-C", page.site.source, "log", "-1", "--format=%cI", "--", page.relative_path, err: File::NULL)
  rescue Errno::ENOENT
    out, status = "", nil
  end
  stamp = status&.success? && !out.strip.empty? ? Time.parse(out.strip) : File.mtime(path)
  page.data["last_modified_at"] = stamp
end
