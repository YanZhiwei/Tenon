using Tenon.Caching.Abstractions;

namespace Tenon.Hangfire.Extensions.Caching;

/// <summary>
/// Hangfire 专用缓存提供程序标识接口
/// </summary>
public interface IHangfireCacheProvider : ICacheProvider
{
}