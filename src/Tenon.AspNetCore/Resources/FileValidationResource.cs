namespace Tenon.AspNetCore.Resources;

/// <summary>
/// 文件验证资源
/// </summary>
public static class FileValidationResource
{
    public const string FileTooLarge = "File Too Large";
    public const string FileSizeExceedsLimit = "The file size cannot exceed {0}MB";
    public const string UnsupportedFileType = "Unsupported File Type";
    public const string UnsupportedFileExtension = "The file extension '{0}' is not supported";
    public const string InvalidFileName = "Invalid File Name";
    public const string FileNameEmpty = "File name cannot be empty";
    public const string FileNameInvalidChars = "File name contains invalid characters";
}