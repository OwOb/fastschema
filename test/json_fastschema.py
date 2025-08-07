from fastschema import Schema, AllSchema, AnySchema, RegexSchema, OptionalSchema


# positiveIntSchema
positiveIntSchema = AllSchema(int, lambda x: 0 < x)

# nonNegativeIntSchema
nonNegativeIntSchema = AllSchema(int, lambda x: 0 <= x)

# nonNegativeIntStringSchema
nonNegativeIntStringSchema = RegexSchema(r'[1-9]\d*|0')


# ytVideolIdSchema
ytVideolIdSchema = RegexSchema(r'[\w-]{11}')

# ytChannelIdSchema
ytChannelIdSchema = RegexSchema(r'UC[\w-]{22}')

# ytApiUrlSchema
ytApiUrlSchema = RegexSchema(r'\/youtubei\/v1(?:\/[a-z_]+)+\/?')


# ytAccessibilityDataSchema
ytAccessibilityDataSchema = AnySchema(
    {'label': str},
    {'accessibilityData': {'label': str}}
)


ytAccessibilitySchema = AnySchema(
    {'label': str},
    {'accessibilityData': ytAccessibilityDataSchema}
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
ytIconChannelTypeSchema = {'iconType': AnySchema('OWNER', 'MODERATOR', 'VERIFIED')}

# ytThumbnailSchema
ytThumbnailSchema = {
    'url': RegexSchema(r'(?:https?\:)\/\/(?:yt\d\.(?:ggpht|googleusercontent)\.com(?:\/(?:ytc|yti))?|(?:www\.)?youtube\.com\/s\/gaming\/emoji|i\.ytimg\.com\/vi\/[\w-]{11})\/.+'),
    OptionalSchema('width'): positiveIntSchema,
    OptionalSchema('height'): positiveIntSchema
}

# ytThumbnailsSchema
ytThumbnailsSchema = [ytThumbnailSchema]

# ytImageSchema
ytImageSchema = {
    'thumbnails': ytThumbnailsSchema,
    OptionalSchema('accessibility'): ytAccessibilitySchema
}

# ytEmojiSchema
ytEmojiSchema = {
    'emojiId': str,
    OptionalSchema('shortcuts'): [str],
    OptionalSchema('searchTerms'): [str],
    OptionalSchema('supportsSkinTone'): bool,
    'image': ytImageSchema,
    OptionalSchema('variantIds'): [str],
    OptionalSchema('isCustomEmoji'): bool
}

# ytRunsEmojiSchema
ytRunsEmojiSchema = {'emoji': ytEmojiSchema}

# ytSimpleTextSchema
ytSimpleTextSchema = str

# ytTextSchema
ytTextSchema = AnySchema(
    ytSimpleTextSchema,
    {
        OptionalSchema('accessibility'): ytAccessibilitySchema,
        'simpleText': ytSimpleTextSchema
    }
)

# ytParamsSchema
ytParamsSchema = RegexSchema(r'[\w-]+(=|%3D){0,2}')

# ytCommandMetadataBrowseTypeSchema
ytCommandMetadataBrowseTypeSchema = {
    'webCommandMetadata': {
        'url': str,
        'webPageType': AnySchema('WEB_PAGE_TYPE_CHANNEL', 'WEB_PAGE_TYPE_BROWSE'),
        'rootVe': nonNegativeIntSchema,
        'apiUrl': ytApiUrlSchema
    }
}

# ytCommandMetadataWatchTypeSchema
ytCommandMetadataWatchTypeSchema = {
    'webCommandMetadata': {
        'url': str,
        'webPageType': 'WEB_PAGE_TYPE_WATCH',
        'rootVe': nonNegativeIntSchema
    }
}

# ytCommandMetadataUnknownTypeSchema
ytCommandMetadataUnknownTypeSchema = {
    'webCommandMetadata': {
        'url': str,
        'webPageType': 'WEB_PAGE_TYPE_UNKNOWN',
        'rootVe': nonNegativeIntSchema
    }
}

# ytCommandMetadataPostSchema
ytCommandMetadataPostSchema = {
    'webCommandMetadata': {
        'sendPost': bool,
        'apiUrl': ytApiUrlSchema
    }
}

# ytCommandMetadataIgnoreSchema
ytCommandMetadataIgnoreSchema = {
    'webCommandMetadata': {
        'ignoreNavigation': bool
    }
}

# ytBrowseEndpointSchema
ytBrowseEndpointSchema = {
    'browseId': AnySchema(ytChannelIdSchema, 'FEhashtag'),
    OptionalSchema('params'): ytParamsSchema,
    OptionalSchema('canonicalBaseUrl'): str
}

# ytWatchEndpointSchema
ytWatchEndpointSchema = {
    'videoId': ytVideolIdSchema,
    'watchEndpointSupportedOnesieConfig': {
        'html5PlaybackOnesieConfig': {
            'commonConfig': {
                'url': RegexSchema(r'(?:https?\:)?\/\/[a-z\-]+\.googlevideo\.com\/.+'),
            }
        }
    }
}

# ytUrlEndpointSchema
ytUrlEndpointSchema = {
    'url': RegexSchema(r'(?:https?\:)?\/\/(?:www\.)?youtube\.com\/.+'),
    'target': 'TARGET_NEW_WINDOW',
    'nofollow': bool
}

# ytNavigationEndpointSchema
ytNavigationEndpointSchema = AnySchema(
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
)

# ytLoggingDirectivesSchema
ytLoggingDirectivesSchema = {
    'trackingParams': ytParamsSchema,
    'visibility': {
        'types': '12'
    },
    'enableDisplayloggerExperiment': bool
}

# ytRunsTextSchema
ytRunsTextSchema = {
    'text': ytTextSchema,
    OptionalSchema('bold'): bool,
    OptionalSchema('italics'): bool,
    OptionalSchema('navigationEndpoint'): ytNavigationEndpointSchema,
    OptionalSchema('loggingDirectives'): ytLoggingDirectivesSchema
}

# ytRunsSchema
ytRunsSchema = [ytRunsTextSchema, ytRunsEmojiSchema]

# ytMessageSchema
ytMessageSchema = {'runs': ytRunsSchema}

# ytContextMenuEndpointSchema
ytContextMenuEndpointSchema = {
    OptionalSchema('clickTrackingParams'): ytParamsSchema,
    'commandMetadata': ytCommandMetadataIgnoreSchema,
    'liveChatItemContextMenuEndpoint': {
        'params': ytParamsSchema
    }
}

# ytAuthorBadgeSchema
ytAuthorBadgeSchema = AnySchema(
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
)

# ytLiveChatTextMessageRendererSchema
ytLiveChatTextMessageRendererSchema = {
    'message': ytMessageSchema,
    'authorName': ytTextSchema,
    'authorPhoto': ytImageSchema,
    OptionalSchema('contextMenuEndpoint'): ytContextMenuEndpointSchema,
    'id': ytParamsSchema,
    'timestampUsec': nonNegativeIntStringSchema,
    OptionalSchema('authorBadges'): [ytAuthorBadgeSchema],
    'authorExternalChannelId': ytChannelIdSchema,
    OptionalSchema('contextMenuAccessibility'): ytAccessibilitySchema,
    'timestampText': ytTextSchema,
    OptionalSchema('trackingParams'): ytParamsSchema
}

# ytSignalServiceEndpointSchema
ytSignalServiceEndpointSchema = {'signal': 'GET_USER_MENTION_SUGGESTIONS'}

# ytClientActionSchema
ytClientActionSchema = {
    'clickTrackingParams': ytParamsSchema,
    'updateCommentVoteAction': {
        'voteCount': ytTextSchema,
        'voteStatus': AnySchema('LIKE', 'INDIFFERENT', 'DISLIKE')
    }
}

# ytPerformCommentActionEndpointSchema
ytPerformCommentActionEndpointSchema = {
    'action': ytParamsSchema,
    'clientActions': [ytClientActionSchema]
}
