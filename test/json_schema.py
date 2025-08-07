from schema import Schema, Optional, Regex, And, Or


# positiveIntSchema
positiveIntSchema = Schema(
    And(int, lambda x: 0 < x),
    name='positiveIntSchema', as_reference=True
)

# nonNegativeIntSchema
nonNegativeIntSchema = Schema(
    And(int, lambda x: 0 <= x),
    name='nonNegativeIntSchema', as_reference=True
)

# nonNegativeIntStringSchema
nonNegativeIntStringSchema = Schema(
    Regex(r'^[1-9]\d*|0$'),
    name='nonNegativeIntStringSchema', as_reference=True
)


# ytVideolIdSchema
ytVideolIdSchema = Schema(
    Regex(r'^[\w-]{11}$'),
    name='ytVideolIdSchema', as_reference=True
)

# ytChannelIdSchema
ytChannelIdSchema = Schema(
    Regex(r'^UC[\w-]{22}$'),
    name='ytChannelIdSchema', as_reference=True
)

# ytApiUrlSchema
ytApiUrlSchema = Schema(
    Regex(r'^\/youtubei\/v1(?:\/[a-z_]+)+\/?$'),
    name='ytApiUrlSchema', as_reference=True
)

# ytAccessibilityDataSchema
__ytAccessibilityDataSchema = Or(
    { 'label': str },
    { 'accessibilityData': None }
)
__ytAccessibilityDataSchema._args[1]['accessibilityData'] = __ytAccessibilityDataSchema     # trick for recursive schema
ytAccessibilityDataSchema = Schema(
    __ytAccessibilityDataSchema,
    name='ytAccessibilityDataSchema', as_reference=True
)

# ytAccessibilitySchema
ytAccessibilitySchema = Schema(
    ytAccessibilityDataSchema,
    name='ytAccessibilitySchema', as_reference=True
)

'''
# ytIconOwnerTypeSchema
ytIconOwnerTypeSchema = Schema(
    { 'iconType': 'OWNER' },
    name='ytIconOwnerTypeSchema', as_reference=True
)

# ytIconModeratorTypeSchema
ytIconModeratorTypeSchema = Schema(
    { 'iconType': 'MODERATOR' },
    name='ytIconModeratorTypeSchema', as_reference=True
)

# ytIconVerifiedTypeSchema
ytIconVerifiedTypeSchema = Schema(
    { 'iconType': 'VERIFIED' },
    name='ytIconVerifiedTypeSchema', as_reference=True
)
'''

# ytIconChannelTypeSchema
ytIconChannelTypeSchema = Schema(
    { 'iconType': Or('OWNER', 'MODERATOR', 'VERIFIED') },
    name='ytIconChannelTypeSchema', as_reference=True
)

# ytThumbnailSchema
ytThumbnailSchema = Schema(
    {
        'url': Regex(r'^(?:https?\:)\/\/(?:yt\d\.(?:ggpht|googleusercontent)\.com(?:\/(?:ytc|yti))?|(?:www\.)?youtube\.com\/s\/gaming\/emoji|i\.ytimg\.com\/vi\/[\w-]{11})\/.+$'),
        Optional('width'): positiveIntSchema,
        Optional('height'): positiveIntSchema
    },
    name='ytThumbnailSchema', as_reference=True
)

# ytThumbnailsSchema
ytThumbnailsSchema = Schema(
    [ytThumbnailSchema],
    name='ytThumbnailsSchema', as_reference=True
)

# ytImageSchema
ytImageSchema = Schema(
    {
        'thumbnails': ytThumbnailsSchema,
        Optional('accessibility'): ytAccessibilitySchema
    },
    name='ytImageSchema', as_reference=True
)

# ytEmojiSchema
ytEmojiSchema = Schema(
    {
        'emojiId': str,
        Optional('shortcuts'): [str],
        Optional('searchTerms'): [str],
        Optional('supportsSkinTone'): bool,
        'image': ytImageSchema,
        Optional('variantIds'): [str],
        Optional('isCustomEmoji'): bool
    },
    name='ytEmojiSchema', as_reference=True
)

# ytRunsEmojiSchema
ytRunsEmojiSchema = Schema(
    {
        'emoji': ytEmojiSchema
    },
    name='ytRunsEmojiSchema', as_reference=True
)

# ytSimpleTextSchema
ytSimpleTextSchema = Schema(
    str,
    name='ytSimpleTextSchema', as_reference=True
)

# ytTextSchema
ytTextSchema = Schema(
    Or(
        ytSimpleTextSchema,
        {
            Optional('accessibility'): ytAccessibilitySchema,
            'simpleText': ytSimpleTextSchema
        }
    ),
    name='ytTextSchema', as_reference=True
)

# ytParamsSchema
ytParamsSchema = Schema(
    Regex(r'^[\w-]+(=|%3D){0,2}$'),
    name='ytParamsSchema', as_reference=True
)

# ytCommandMetadataBrowseTypeSchema
ytCommandMetadataBrowseTypeSchema = Schema(
    {
        'webCommandMetadata': Or(
            {
                'url': str,
                'webPageType': Or('WEB_PAGE_TYPE_CHANNEL', 'WEB_PAGE_TYPE_BROWSE'),
                'rootVe': nonNegativeIntSchema,
                'apiUrl': ytApiUrlSchema
            }
        )
    },
    name='ytCommandMetadataBrowseTypeSchema', as_reference=True
)

# ytCommandMetadataWatchTypeSchema
ytCommandMetadataWatchTypeSchema = Schema(
    {
        'webCommandMetadata': {
            'url': str,
            'webPageType': 'WEB_PAGE_TYPE_WATCH',
            'rootVe': nonNegativeIntSchema
        }
    },
    name='ytCommandMetadataWatchTypeSchema', as_reference=True
)

# ytCommandMetadataUnknownTypeSchema
ytCommandMetadataUnknownTypeSchema = Schema(
    {
        'webCommandMetadata': {
            'url': str,
            'webPageType': 'WEB_PAGE_TYPE_UNKNOWN',
            'rootVe': nonNegativeIntSchema
        }
    },
    name='ytCommandMetadataUnknownTypeSchema', as_reference=True
)

# ytCommandMetadataPostSchema
ytCommandMetadataPostSchema = Schema(
    {
        'webCommandMetadata': {
            'sendPost': bool,
            'apiUrl': ytApiUrlSchema
        }
    },
    name='ytCommandMetadataPostSchema', as_reference=True
)

# ytCommandMetadataIgnoreSchema
ytCommandMetadataIgnoreSchema = Schema(
    {
        'webCommandMetadata': {
            'ignoreNavigation': bool
        }
    },
    name='ytCommandMetadataIgnoreSchema', as_reference=True
)

# ytBrowseEndpointSchema
ytBrowseEndpointSchema = Schema(
    {
        'browseId': Or(ytChannelIdSchema, 'FEhashtag'),
        Optional('params'): ytParamsSchema,
        Optional('canonicalBaseUrl'): str
    },
    name='ytBrowseEndpointSchema', as_reference=True
)

# ytWatchEndpointSchema
ytWatchEndpointSchema = Schema(
    {
        'videoId': ytVideolIdSchema,
        'watchEndpointSupportedOnesieConfig': {
            'html5PlaybackOnesieConfig': {
                'commonConfig': {
                    'url': Regex(r'^(?:https?\:)?\/\/[a-z\-]+\.googlevideo\.com\/.+$'),                }
            }
        }
    },
    name='ytWatchEndpointSchema', as_reference=True
)

# ytUrlEndpointSchema
ytUrlEndpointSchema = Schema(
    {
        'url': Regex(r'^(?:https?\:)?\/\/(?:www\.)?youtube\.com\/.+$'),
        'target': 'TARGET_NEW_WINDOW',
        'nofollow': bool
    },
    name='ytUrlEndpointSchema', as_reference=True
)

# ytNavigationEndpointSchema
ytNavigationEndpointSchema = Schema(
    Or(
        {
            'clickTrackingParams': ytParamsSchema,
            'commandMetadata': ytCommandMetadataBrowseTypeSchema,
            'browseEndpoint': ytBrowseEndpointSchema
        },
        {
            'clickTrackingParams': ytParamsSchema,
            'commandMetadata': ytCommandMetadataWatchTypeSchema,
            'watchEndpoint': ytWatchEndpointSchema
        },
        {
            'clickTrackingParams': ytParamsSchema,
            'commandMetadata': ytCommandMetadataUnknownTypeSchema,
            'urlEndpoint': ytUrlEndpointSchema
        }
    ),
    name='ytNavigationEndpointSchema', as_reference=True
)

# ytLoggingDirectivesSchema
ytLoggingDirectivesSchema = Schema(
    {
        'trackingParams': ytParamsSchema,
        'visibility': {
            'types': '12'
        },
        'enableDisplayloggerExperiment': bool
    },
    name='ytLoggingDirectivesSchema', as_reference=True
)

# ytRunsTextSchema
ytRunsTextSchema = Schema(
    {
        'text': ytTextSchema,
        Optional('bold'): bool,
        Optional('italics'): bool,
        Optional('navigationEndpoint'): ytNavigationEndpointSchema,
        Optional('loggingDirectives'): ytLoggingDirectivesSchema
    },
    name='ytRunsTextSchema', as_reference=True
)

# ytRunsSchema
ytRunsSchema = Schema(
    [Or(ytRunsTextSchema, ytRunsEmojiSchema)],
    name='ytRunsSchema', as_reference=True
)

# ytMessageSchema
ytMessageSchema = Schema(
    { 'runs': ytRunsSchema },
    name='ytMessageSchema', as_reference=True
)

# ytContextMenuEndpointSchema
ytContextMenuEndpointSchema = Schema(
    {
        Optional('clickTrackingParams'): ytParamsSchema,
        'commandMetadata': ytCommandMetadataIgnoreSchema,
        'liveChatItemContextMenuEndpoint': {
            'params': ytParamsSchema
        }
    },
    name='ytContextMenuEndpointSchema', as_reference=True
)

# ytAuthorBadgeSchema
ytAuthorBadgeSchema = Schema(
    Or(
        {
            'liveChatAuthorBadgeRenderer': {
                'icon': ytIconChannelTypeSchema,
                'tooltip': ytTextSchema,
                'accessibility': ytAccessibilitySchema
            }
        },
        {
            'liveChatAuthorBadgeRenderer': {
                'customThumbnail': ytImageSchema,
                'tooltip': ytTextSchema,
                'accessibility': ytAccessibilitySchema
            }
        }
    ),
    name='ytAuthorBadgeSchema', as_reference=True
)

# ytLiveChatTextMessageRendererSchema
ytLiveChatTextMessageRendererSchema = Schema(
    {
        'message': ytMessageSchema,
        'authorName': ytTextSchema,
        'authorPhoto': ytImageSchema,
        Optional('contextMenuEndpoint'): ytContextMenuEndpointSchema,
        'id': ytParamsSchema,
        'timestampUsec': nonNegativeIntStringSchema,
        Optional('authorBadges'): [ytAuthorBadgeSchema],
        'authorExternalChannelId': ytChannelIdSchema,
        Optional('contextMenuAccessibility'): ytAccessibilitySchema,
        'timestampText': ytTextSchema,
        Optional('trackingParams'): ytParamsSchema
    },
    name='ytLiveChatTextMessageRendererSchema', as_reference=True
)

# ytSignalServiceEndpointSchema
ytSignalServiceEndpointSchema = Schema(
    { 'signal': 'GET_USER_MENTION_SUGGESTIONS' },
    name='ytSignalServiceEndpointSchema', as_reference=True
)

# ytClientActionSchema
ytClientActionSchema = Schema(
    {
        'clickTrackingParams': ytParamsSchema,
        'updateCommentVoteAction': {
            'voteCount': ytTextSchema,
            'voteStatus': Or('LIKE', 'INDIFFERENT', 'DISLIKE')
        }
    },
    name='ytClientActionSchema', as_reference=True
)

# ytPerformCommentActionEndpointSchema
ytPerformCommentActionEndpointSchema = Schema(
    {
        'action': ytParamsSchema,
        'clientActions': [ytClientActionSchema]
    },
    name='ytPerformCommentActionEndpointSchema', as_reference=True
)